-- Datenbank erstellen (Hinweis: Dies muss oft separat ausgeführt werden)
CREATE DATABASE it_service_dashboard;

-- Erweiterung für UUIDs laden (empfohlen für Primärschlüssel)
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

---
--- 1. STAMMDATEN: KUNDEN & KATEGORIEN
---

-- Tabelle für Kundenprofile
CREATE TABLE customers (
    customer_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(255) NOT NULL,
    short_name VARCHAR(50) UNIQUE, -- z.B. "ACME_CORP"
    contact_person VARCHAR(255),
    email VARCHAR(255),
    created_at TIMESTAMPTZ DEFAULT NOW(),
    is_active BOOLEAN DEFAULT TRUE
);

-- Übergeordnete Kategorien (Infrastruktur, Automatisierung, Support, etc.)
CREATE TABLE service_categories (
    category_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(100) NOT NULL, -- 'Infrastruktur', 'Automatisierung'
    description TEXT
);

---
--- 2. DIENSTLEISTUNGS-DEFINITION (KATALOG)
---

-- Spezifische Dienstleistungen innerhalb einer Kategorie
CREATE TABLE services (
    service_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    category_id UUID REFERENCES service_categories(category_id),
    name VARCHAR(255) NOT NULL, -- 'Backup Management', 'Netzwerk Monitoring'
    description TEXT
);

-- Verknüpfung: Welcher Kunde hat welche Dienstleistungen abonniert?
CREATE TABLE customer_services (
    customer_service_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    customer_id UUID REFERENCES customers(customer_id) ON DELETE CASCADE,
    service_id UUID REFERENCES services(service_id) ON DELETE CASCADE,
    sla_details TEXT, -- Spezifische Vereinbarungen für diesen Kunden
    valid_from DATE DEFAULT CURRENT_DATE,
    valid_to DATE
);

---
--- 3. AUFGABEN & RECURRING LOGIC
---

-- Typen für die Wiederholung
CREATE TYPE recurrence_interval AS ENUM ('daily', 'weekly', 'monthly', 'quarterly', 'yearly', 'manual');

-- Typen für den Status
CREATE TYPE task_status AS ENUM ('todo', 'in_progress', 'done', 'skipped', 'overdue');

-- Aufgaben-Definition (Was muss getan werden?)
CREATE TABLE tasks (
    task_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    customer_service_id UUID REFERENCES customer_services(customer_service_id) ON DELETE CASCADE,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    is_recurring BOOLEAN DEFAULT FALSE,
    recurrence_type recurrence_interval DEFAULT 'manual',
    due_date TIMESTAMPTZ, -- Nächster Fälligkeitstermin
    current_status task_status DEFAULT 'todo',
    last_completed_at TIMESTAMPTZ,
    assigned_technician VARCHAR(100)
);

---
--- 4. DOKUMENTE & REFERENZEN
---

-- Externe Links zu Dokumentationen, Anforderungen oder Lifecycle-Infos
CREATE TABLE external_references (
    reference_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    -- Kann entweder an einen Kunden, eine Dienstleistung oder eine spezifische Aufgabe gebunden sein
    customer_id UUID REFERENCES customers(customer_id),
    task_id UUID REFERENCES tasks(task_id),
    label VARCHAR(255) NOT NULL, -- 'Backup Konzept PDF', 'Lifecycle Anforderung v2'
    url TEXT NOT NULL, -- Der Link zum Dokument (SharePoint, Wiki, etc.)
    ref_type VARCHAR(50), -- 'documentation', 'lifecycle', 'compliance'
    created_at TIMESTAMPTZ DEFAULT NOW()
);

---
--- 5. HISTORIE (LOGBUCH)
---

-- Um erledigte Aufgaben zu tracken (für das Monitoring/Reporting)
CREATE TABLE task_history (
    history_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    task_id UUID REFERENCES tasks(task_id),
    completed_at TIMESTAMPTZ DEFAULT NOW(),
    status_reached task_status,
    technician_note TEXT,
    duration_minutes INTEGER -- Zeitaufwand für das Dashboard
);