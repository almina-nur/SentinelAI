CREATE TABLE IF NOT EXISTS security_logs (
    timestamp TIMESTAMP,
    ip TEXT,
    "user" TEXT,
    threat_type TEXT,
    mitre_id TEXT,
    reason TEXT
);
