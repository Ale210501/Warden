# Logstash Configuration
#
# Parse Cowrie and Dionaea honeypot logs and send to Elasticsearch

# Cowrie SSH Honeypot
# - Parses JSON logs from Cowrie
# - Extracts login attempts, commands, sessions
# - Index: cowrie-YYYY.MM.dd

# Dionaea Multi-Protocol Honeypot  
# - Parses plain text logs
# - Extracts FTP, SMB, MySQL, MSSQL, SIP connections
# - Index: dionaea-YYYY.MM.dd

# Elasticsearch Output
# - Host: elasticsearch:9200
# - Daily indices for better management
# - GeoIP enrichment for source IPs

# Usage:
# docker-compose restart logstash
