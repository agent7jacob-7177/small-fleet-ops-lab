CREATE VIEW whereami AS
  SELECT host(inet_server_addr()) AS server,
         CASE WHEN pg_is_in_recovery() THEN 'standby'
              ELSE 'primary' END AS role;
CREATE TABLE probe (
  id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  source text NOT NULL,
  server inet NOT NULL DEFAULT inet_server_addr(),
  written timestamptz NOT NULL DEFAULT now()
);
