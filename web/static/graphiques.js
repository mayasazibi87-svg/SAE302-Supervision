// Page d'un agent : trois courbes (processeur, mémoire, disque) avec leur seuil.
const zone = document.getElementById("graphiques");
const boutons = document.querySelectorAll("[data-periode]");
const MINUTE = 60000, HEURE = 60 * MINUTE;
// Écart entre deux repères de l'axe du temps, et délai de rafraîchissement
const REGLAGES = {
  "15min": { pas: 3 * MINUTE, format: { hour: "2-digit", minute: "2-digit" }, delai: 5000 },
  "1h": { pas: 10 * MINUTE, format: { hour: "2-digit", minute: "2-digit" }, delai: 5000 },
  "24h": { pas: 3 * HEURE, format: { hour: "2-digit", minute: "2-digit" }, delai: 60000 },
  "7j": { pas: 24 * HEURE, format: { weekday: "short", day: "numeric" }, delai: 60000 },
};
let periode = "15min", minuterie, demande = 0;

// Petit module Chart.js : dessine la ligne du seuil et sa valeur.
const ligneSeuil = {
  id: "ligneSeuil",
  afterDatasetsDraw(graphique) {
    const { ctx, chartArea: cadre, scales } = graphique;
    const valeur = graphique.options.seuil;
    if (valeur === undefined) return;
    const y = scales.y.getPixelForValue(valeur);
    ctx.save();
    ctx.font = "12px system-ui, sans-serif";
    ctx.strokeStyle = "#dc3c3d";
    ctx.lineWidth = 1.5;
    ctx.setLineDash([6, 4]);
    ctx.beginPath(); ctx.moveTo(cadre.left, y); ctx.lineTo(cadre.right, y); ctx.stroke();
    ctx.fillStyle = "#16222d";
    ctx.textBaseline = "middle";
    ctx.fillText(`seuil ${valeur.toLocaleString("fr-FR")}`, cadre.right + 8, y);
    ctx.restore();
  },
};

function reperesTemps(axe) {
  const pas = REGLAGES[periode].pas;
  const decalage = new Date(axe.max).getTimezoneOffset() * MINUTE;    // pour tomber sur des heures locales rondes
  axe.ticks = [];
  for (let t = Math.ceil((axe.min - decalage) / pas) * pas + decalage; t <= axe.max; t += pas) axe.ticks.push({ value: t });
}

const graphiques = [...zone.querySelectorAll("canvas")].map(canvas => new Chart(canvas, {
  type: "line",
  data: { datasets: [{ data: [], borderColor: "#257de0", backgroundColor: "#257de0",
                       borderWidth: 2, pointRadius: 0, pointHoverRadius: 5, spanGaps: false }] },
  plugins: [ligneSeuil],
  options: {
    animation: false, maintainAspectRatio: false, parsing: false, normalized: true,
    layout: { padding: { right: 70, top: 6 } },
    interaction: { mode: "index", intersect: false },
    scales: {
      x: { type: "linear", grid: { display: false }, afterBuildTicks: reperesTemps,
           ticks: { maxRotation: 0, autoSkipPadding: 12, color: "#586673",
                    callback: t => new Date(t).toLocaleString("fr-FR", REGLAGES[periode].format) } },
      y: { min: 0, max: 100, ticks: { stepSize: 25, color: "#586673" }, grid: { color: "#e3e9ec" }, border: { display: false } },
    },
    plugins: {
      legend: { display: false },
      tooltip: { displayColors: false, callbacks: {
        title: elements => elements.length ? new Date(elements[0].parsed.x).toLocaleString("fr-FR") : "",
        label: element => `${element.parsed.y.toLocaleString("fr-FR")} %`,
      } },
    },
  },
}));

async function charger() {
  clearTimeout(minuterie);
  const numero = ++demande;               // si on change de période, l'ancienne réponse est ignorée
  try {
    const reponse = await fetch(`${zone.dataset.url}?periode=${periode}`);
    if (reponse.status === 401) { location.href = "/connexion"; return; }
    if (!reponse.ok) throw new Error(reponse.status);
    const donnees = await reponse.json();
    if (numero !== demande) return;
    for (const graphique of graphiques) {
      const metrique = graphique.canvas.dataset.metrique;
      graphique.data.datasets[0].data = donnees.points.map(p => ({ x: p.t, y: p[metrique] }));
      graphique.options.seuil = donnees.seuils[metrique];
      graphique.options.scales.x.min = donnees.debut;
      graphique.options.scales.x.max = donnees.fin;
      graphique.update();
    }
    document.getElementById("panne").hidden = true;
  } catch {
    if (numero !== demande) return;
    document.getElementById("panne").hidden = false;
  }
  minuterie = setTimeout(charger, REGLAGES[periode].delai);
}

boutons.forEach(bouton => bouton.addEventListener("click", () => {
  periode = bouton.dataset.periode;
  boutons.forEach(b => b.setAttribute("aria-pressed", b === bouton));
  charger();
}));
charger();
