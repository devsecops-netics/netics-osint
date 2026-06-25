// Ejecutado por MongoDB al crear la BD por primera vez

db = db.getSiblingDB("netics_osint");

// --- menciones ---
// indice unico para evitar duplicados por plataforma
db.mentions.createIndex(
    { external_id: 1, platform: 1 },
    { unique: true, name: "uq_external_platform" }
);

// consultas por fecha (el más usado en list_mentions)
db.mentions.createIndex(
    { collected_at: -1 },
    { name: "idx_collected_at" }
);

// filtros combinados frecuentes
db.mentions.createIndex(
    { platform: 1, collected_at: -1 },
    { name: "idx_platform_date" }
);

db.mentions.createIndex(
    { sentiment: 1, collected_at: -1 },
    { name: "idx_sentiment_date" }
);

// worker batch — busca no procesados
db.mentions.createIndex(
    { processed: 1, collected_at: 1 },
    { name: "idx_unprocessed" }
);

// TTL: auto-elimina menciones con más de 90 días
db.mentions.createIndex(
    { collected_at: 1 },
    { expireAfterSeconds: 7776000, name: "ttl_90d" }
);

// --- alertas ---
db.alerts.createIndex(
    { resolved: 1, created_at: -1 },
    { name: "idx_active_alerts" }
);

// --- keywords ---
db.keywords.createIndex(
    { keyword: 1 },
    { unique: true, name: "uq_keyword" }
);

db.keywords.createIndex(
    { active: 1 },
    { name: "idx_active_keywords" }
);

print("netics_osint: índices creados correctamente");
