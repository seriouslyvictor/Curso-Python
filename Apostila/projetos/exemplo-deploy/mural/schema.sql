CREATE TABLE IF NOT EXISTS recados (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    autor     TEXT NOT NULL,
    texto     TEXT NOT NULL,
    criado_em TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
);
