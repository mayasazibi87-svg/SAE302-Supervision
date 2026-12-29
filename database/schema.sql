-- ==========================================
-- SAE 302 - Supervision d'un parc informatique
-- Auteur : Marwan
-- SGBD : PostgreSQL
-- ==========================================

BEGIN;

-- Table des administrateurs

CREATE TABLE administrateurs (
    id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    identifiant VARCHAR(50) NOT NULL UNIQUE,
    mot_de_passe_hash TEXT NOT NULL,
    date_creation TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Table des agents

CREATE TABLE agents (
    id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nom VARCHAR(100) NOT NULL UNIQUE,
    adresse_ip INET,
    secret_hash TEXT NOT NULL,
    derniere_mesure TIMESTAMPTZ
);

-- Table des mesures système

CREATE TABLE mesures (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    agent_id INTEGER NOT NULL,

    cpu NUMERIC(5,2) NOT NULL
        CHECK (cpu BETWEEN 0 AND 100),

    ram NUMERIC(5,2) NOT NULL
        CHECK (ram BETWEEN 0 AND 100),

    disque NUMERIC(5,2) NOT NULL
        CHECK (disque BETWEEN 0 AND 100),

    horodatage TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT fk_mesures_agent
        FOREIGN KEY (agent_id)
        REFERENCES agents(id)
        ON DELETE RESTRICT
);

-- Table des seuils d'alerte

CREATE TABLE seuils (
    id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    agent_id INTEGER NOT NULL,

    administrateur_id INTEGER NOT NULL,

    metrique VARCHAR(20) NOT NULL
        CHECK (metrique IN ('cpu', 'ram', 'disque')),

    valeur NUMERIC(5,2) NOT NULL
        CHECK (valeur BETWEEN 0 AND 100),

    CONSTRAINT fk_seuils_agent
        FOREIGN KEY (agent_id)
        REFERENCES agents(id)
        ON DELETE CASCADE,

    CONSTRAINT fk_seuils_administrateur
        FOREIGN KEY (administrateur_id)
        REFERENCES administrateurs(id)
        ON DELETE RESTRICT,

    CONSTRAINT unique_seuil_agent
        UNIQUE (agent_id, metrique)
);


-- Index pour accélérer la consultation
-- des dernières mesures et de l'historique

CREATE INDEX idx_mesures_agent_date
ON mesures (agent_id, horodatage DESC);

-- Index pour faciliter la recherche
-- et la purge des anciennes mesures

CREATE INDEX idx_mesures_horodatage
ON mesures (horodatage);

-- Consultation des comptes administrateurs
-- pour l'authentification

GRANT SELECT ON administrateurs TO sae302_app;

-- Consultation des agents

GRANT SELECT ON agents TO sae302_app;

-- Actualisation des informations des agents

GRANT UPDATE (adresse_ip, derniere_mesure)
ON agents TO sae302_app;

-- Enregistrement et consultation des mesures

GRANT SELECT, INSERT ON mesures TO sae302_app;

-- Gestion des seuils

GRANT SELECT, INSERT, UPDATE, DELETE
ON seuils TO sae302_app;

-- Validation de la transaction

COMMIT;
