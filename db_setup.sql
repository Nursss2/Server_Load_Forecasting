CREATE TABLE server_metrics (
    id SERIAL PRIMARY KEY,
    timestamp TIMESTAMP,
    cpu_usage FLOAT,
    ram_usage FLOAT,
    network_traffic FLOAT
);