# PostgreSQL Database Configuration for TalkBot

## Environment Variables
export DATABASE_URL="postgresql://postgres:password@localhost:5432/talkbot_db"

## Docker PostgreSQL Setup
```bash
# Run PostgreSQL container
docker run --name talkbot-postgres \
  -e POSTGRES_DB=talkbot_db \
  -e POSTGRES_USER=postgres \
  -e POSTGRES_PASSWORD=password \
  -p 5432:5432 \
  -d postgres:15

# Connect to database
docker exec -it talkbot-postgres psql -U postgres -d talkbot_db
```

## Manual PostgreSQL Setup
```sql
-- Create database
CREATE DATABASE talkbot_db;

-- Create user (optional)
CREATE USER talkbot_user WITH PASSWORD 'talkbot_password';
GRANT ALL PRIVILEGES ON DATABASE talkbot_db TO talkbot_user;
```

## Connection String Options
```bash
# Local PostgreSQL
DATABASE_URL="postgresql://postgres:password@localhost:5432/talkbot_db"

# Custom user
DATABASE_URL="postgresql://talkbot_user:talkbot_password@localhost:5432/talkbot_db"

# Remote PostgreSQL
DATABASE_URL="postgresql://user:password@remote-host:5432/talkbot_db"

# AWS RDS
DATABASE_URL="postgresql://username:password@rds-endpoint.region.rds.amazonaws.com:5432/talkbot_db"
```

## Installation
```bash
# Install PostgreSQL driver
pip install psycopg2-binary

# Or install from requirements
pip install -r requirements.txt
```

## Database Migration
The application will automatically create all tables on startup using SQLAlchemy metadata.

## Backup & Restore
```bash
# Backup
pg_dump -U postgres -h localhost talkbot_db > talkbot_backup.sql

# Restore
psql -U postgres -h localhost talkbot_db < talkbot_backup.sql
```
