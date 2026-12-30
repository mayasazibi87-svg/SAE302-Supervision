// Page d'accueil : demande les dernières valeurs toutes les 5 secondes et redessine les cartes.
const NOMS = { cpu: "Processeur", ram: "Mémoire", disque: "Disque" };
const zone = document.getElementById("agents");
const modeleCarte = document.getElementById("modele-carte").content;
const modeleJauge = document.getElementById("modele-jauge").content;

function texteAge(secondes) {
  if (secondes === null) return "Aucune mesure reçue";
  if (secondes < 60) return `Mesure reçue il y a ${secondes} s`;
  if (secondes < 3600) return `Dernière mesure il y a ${Math.floor(secondes / 60)} min`;
  if (secondes < 86400) return `Dernière mesure il y a ${Math.floor(secondes / 3600)} h`;
  return `Dernière mesure il y a ${Math.floor(secondes / 86400)} j`;
}

function creerJauge(nom, mesure) {
  const jauge = modeleJauge.cloneNode(true).firstElementChild;
  jauge.classList.toggle("alerte", mesure.alerte);
  jauge.querySelector("dt").textContent = nom;
  jauge.querySelector("dd").textContent = `${mesure.valeur.toLocaleString("fr-FR")} %`;
  jauge.querySelector(".plein").style.width = `${mesure.valeur}%`;
  const repere = jauge.querySelector(".repere");          // trait du seuil, absent s'il n'y en a pas
  repere.hidden = mesure.seuil === null;
  repere.style.left = `calc(${mesure.seuil}% - 1px)`;
  return jauge;
}

function creerCarte(agent) {
  const carte = modeleCarte.cloneNode(true).firstElementChild;
  carte.href = `/agents/${agent.id}`;
  carte.classList.add(agent.etat);
  // textContent et pas innerHTML : un nom piégé ne peut pas injecter de code.
  carte.querySelector("h2").textContent = agent.nom;
  const etat = carte.querySelector(".etat");
  etat.classList.add(agent.etat);
  etat.textContent = agent.etat;
  for (const [cle, nom] of Object.entries(NOMS)) {
    if (agent.valeurs[cle]) carte.querySelector("dl").append(creerJauge(nom, agent.valeurs[cle]));
  }
  carte.querySelector(".age").textContent = texteAge(agent.age);
  return carte;
}

function resumer(agents) {
  if (!agents.length) return "Aucun agent enregistré. Lance un agent pour le voir apparaître ici.";
  const compter = etat => agents.filter(a => a.etat === etat).length;
  const total = `${agents.length} agent${agents.length > 1 ? "s" : ""}`;
  return `${total} : ${compter("alerte")} en alerte, ${compter("silencieux")} sans réponse`;
}

async function actualiser() {
  try {
    const reponse = await fetch("/api/agents");
    if (reponse.status === 401) { location.href = "/connexion"; return; }
    if (!reponse.ok) throw new Error(reponse.status);
    const agents = await reponse.json();
    // On garde le focus clavier sur la même carte après le rafraîchissement.
    const lienActif = document.activeElement?.getAttribute("href");
    zone.replaceChildren(...agents.map(creerCarte));
    if (lienActif) zone.querySelector(`a[href="${lienActif}"]`)?.focus();
    const resume = resumer(agents);
    const cible = document.getElementById("resume");
    if (cible.textContent !== resume) cible.textContent = resume;
    document.getElementById("panne").hidden = true;
  } catch {
    document.getElementById("panne").hidden = false;
  }
  setTimeout(actualiser, 5000);
}
actualiser();
