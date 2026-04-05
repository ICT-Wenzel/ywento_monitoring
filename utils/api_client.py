from supabase import Client


# ─── CUSTOMERS ───────────────────────────────────────────────────────────────

def get_active_customers(supabase: Client):
    try:
        return supabase.table("customers").select("*").eq("is_active", True).order("name").execute().data
    except Exception as e:
        raise Exception(f"Fehler beim Laden der Kunden: {e}")

def create_customer(supabase: Client, name: str, short_name: str = None,
                    contact_person: str = None, email: str = None):
    try:
        return supabase.table("customers").insert({
            "name": name,
            "short_name": short_name or None,
            "contact_person": contact_person or None,
            "email": email or None,
        }).execute().data[0]
    except Exception as e:
        raise Exception(f"Fehler beim Erstellen des Kunden: {e}")

def update_customer(supabase: Client, customer_id: str, name: str = None,
                    short_name: str = None, contact_person: str = None,
                    email: str = None, is_active: bool = None):
    try:
        data = {}
        if name is not None:            data["name"] = name
        if short_name is not None:      data["short_name"] = short_name or None
        if contact_person is not None:  data["contact_person"] = contact_person or None
        if email is not None:           data["email"] = email or None
        if is_active is not None:       data["is_active"] = is_active
        return supabase.table("customers").update(data).eq("customer_id", customer_id).execute().data[0]
    except Exception as e:
        raise Exception(f"Fehler beim Aktualisieren des Kunden: {e}")

def delete_customer(supabase: Client, customer_id: str, soft: bool = True):
    try:
        if soft:
            return supabase.table("customers").update({"is_active": False}).eq("customer_id", customer_id).execute().data[0]
        else:
            return supabase.table("customers").delete().eq("customer_id", customer_id).execute().data[0]
    except Exception as e:
        raise Exception(f"Fehler beim Löschen des Kunden: {e}")


# ─── SERVICE CATEGORIES ──────────────────────────────────────────────────────

def get_service_categories(supabase: Client):
    try:
        return supabase.table("service_categories").select("*").order("name").execute().data
    except Exception as e:
        raise Exception(f"Fehler beim Laden der Kategorien: {e}")

def create_service_category(supabase: Client, name: str, description: str = None):
    try:
        return supabase.table("service_categories").insert({
            "name": name,
            "description": description or None,
        }).execute().data[0]
    except Exception as e:
        raise Exception(f"Fehler beim Erstellen der Kategorie: {e}")

def update_service_category(supabase: Client, category_id: str, name: str = None, description: str = None):
    try:
        data = {}
        if name is not None:        data["name"] = name
        if description is not None: data["description"] = description or None
        return supabase.table("service_categories").update(data).eq("category_id", category_id).execute().data[0]
    except Exception as e:
        raise Exception(f"Fehler beim Aktualisieren der Kategorie: {e}")

def delete_service_category(supabase: Client, category_id: str):
    try:
        return supabase.table("service_categories").delete().eq("category_id", category_id).execute().data[0]
    except Exception as e:
        raise Exception(f"Fehler beim Löschen der Kategorie: {e}")


# ─── SERVICES ────────────────────────────────────────────────────────────────

def get_services(supabase: Client):
    try:
        return supabase.table("services").select("*, service_categories(name)").order("name").execute().data
    except Exception as e:
        raise Exception(f"Fehler beim Laden der Services: {e}")

def create_service(supabase: Client, name: str, category_id: str = None, description: str = None):
    try:
        return supabase.table("services").insert({
            "name": name,
            "category_id": category_id or None,
            "description": description or None,
        }).execute().data[0]
    except Exception as e:
        raise Exception(f"Fehler beim Erstellen des Services: {e}")

def update_service(supabase: Client, service_id: str, name: str = None,
                   category_id: str = None, description: str = None):
    try:
        data = {}
        if name is not None:        data["name"] = name
        if category_id is not None: data["category_id"] = category_id or None
        if description is not None: data["description"] = description or None
        return supabase.table("services").update(data).eq("service_id", service_id).execute().data[0]
    except Exception as e:
        raise Exception(f"Fehler beim Aktualisieren des Services: {e}")

def delete_service(supabase: Client, service_id: str):
    try:
        return supabase.table("services").delete().eq("service_id", service_id).execute().data[0]
    except Exception as e:
        raise Exception(f"Fehler beim Löschen des Services: {e}")


# ─── CUSTOMER SERVICES ───────────────────────────────────────────────────────

def get_customer_services(supabase: Client, customer_id: str):
    try:
        return supabase.table("customer_services").select(
            "*, services(name, description, service_categories(name))"
        ).eq("customer_id", customer_id).execute().data
    except Exception as e:
        raise Exception(f"Fehler beim Laden der Kunden-Services: {e}")

def assign_service_to_customer(supabase: Client, customer_id: str, service_id: str,
                                sla_details: str = None, valid_from: str = None, valid_to: str = None):
    try:
        return supabase.table("customer_services").insert({
            "customer_id": customer_id,
            "service_id": service_id,
            "sla_details": sla_details or None,
            "valid_from": valid_from or None,
            "valid_to": valid_to or None,
        }).execute().data[0]
    except Exception as e:
        raise Exception(f"Fehler beim Zuweisen des Services: {e}")

def update_customer_service(supabase: Client, customer_service_id: str,
                             sla_details: str = None, valid_from: str = None, valid_to: str = None):
    try:
        data = {}
        if sla_details is not None: data["sla_details"] = sla_details or None
        if valid_from is not None:  data["valid_from"] = valid_from or None
        if valid_to is not None:    data["valid_to"] = valid_to or None
        return supabase.table("customer_services").update(data).eq("customer_service_id", customer_service_id).execute().data[0]
    except Exception as e:
        raise Exception(f"Fehler beim Aktualisieren des Kunden-Services: {e}")

def remove_customer_service(supabase: Client, customer_service_id: str):
    try:
        return supabase.table("customer_services").delete().eq("customer_service_id", customer_service_id).execute().data[0]
    except Exception as e:
        raise Exception(f"Fehler beim Entfernen des Services: {e}")


# ─── TASKS ───────────────────────────────────────────────────────────────────

def get_customer_tasks(supabase: Client, customer_id: str):
    try:
        return supabase.table("tasks").select(
            "*, customer_services!inner(customer_id)"
        ).eq("customer_services.customer_id", customer_id).execute().data
    except Exception as e:
        raise Exception(f"Fehler beim Laden der Aufgaben: {e}")

def get_all_tasks(supabase: Client):
    try:
        return supabase.table("tasks").select(
            "*, customer_services(customer_id, services(name))"
        ).order("due_date").execute().data
    except Exception as e:
        raise Exception(f"Fehler beim Laden aller Aufgaben: {e}")

def create_task(supabase: Client, customer_service_id: str, title: str,
                description: str = None, is_recurring: bool = False,
                recurrence_type: str = "manual", due_date: str = None,
                assigned_technician: str = None):
    try:
        return supabase.table("tasks").insert({
            "customer_service_id": customer_service_id,
            "title": title,
            "description": description or None,
            "is_recurring": is_recurring,
            "recurrence_type": recurrence_type,
            "due_date": due_date or None,
            "assigned_technician": assigned_technician or None,
            "current_status": "todo",
        }).execute().data[0]
    except Exception as e:
        raise Exception(f"Fehler beim Erstellen der Aufgabe: {e}")

def update_task(supabase: Client, task_id: str, title: str = None,
                description: str = None, is_recurring: bool = None,
                recurrence_type: str = None, due_date: str = None,
                current_status: str = None, assigned_technician: str = None):
    try:
        data = {}
        if title is not None:               data["title"] = title
        if description is not None:         data["description"] = description or None
        if is_recurring is not None:        data["is_recurring"] = is_recurring
        if recurrence_type is not None:     data["recurrence_type"] = recurrence_type
        if due_date is not None:            data["due_date"] = due_date or None
        if current_status is not None:      data["current_status"] = current_status
        if assigned_technician is not None: data["assigned_technician"] = assigned_technician or None
        return supabase.table("tasks").update(data).eq("task_id", task_id).execute().data[0]
    except Exception as e:
        raise Exception(f"Fehler beim Aktualisieren der Aufgabe: {e}")

def delete_task(supabase: Client, task_id: str):
    try:
        return supabase.table("tasks").delete().eq("task_id", task_id).execute().data[0]
    except Exception as e:
        raise Exception(f"Fehler beim Löschen der Aufgabe: {e}")

def complete_task(supabase: Client, task_id: str, technician_note: str = None,
                  duration_minutes: int = None):
    try:
        # Task auf done setzen
        supabase.table("tasks").update({
            "current_status": "done",
            "last_completed_at": "now()",
        }).eq("task_id", task_id).execute()

        # History-Eintrag erstellen
        return supabase.table("task_history").insert({
            "task_id": task_id,
            "status_reached": "done",
            "technician_note": technician_note or None,
            "duration_minutes": duration_minutes or None,
        }).execute().data[0]
    except Exception as e:
        raise Exception(f"Fehler beim Abschliessen der Aufgabe: {e}")


# ─── EXTERNAL REFERENCES ─────────────────────────────────────────────────────

def get_customer_references(supabase: Client, customer_id: str):
    try:
        return supabase.table("external_references").select("*").eq("customer_id", customer_id).execute().data
    except Exception as e:
        raise Exception(f"Fehler beim Laden der Referenzen: {e}")

def create_reference(supabase: Client, label: str, url: str, ref_type: str = None,
                     customer_id: str = None, task_id: str = None):
    try:
        return supabase.table("external_references").insert({
            "label": label,
            "url": url,
            "ref_type": ref_type or None,
            "customer_id": customer_id or None,
            "task_id": task_id or None,
        }).execute().data[0]
    except Exception as e:
        raise Exception(f"Fehler beim Erstellen der Referenz: {e}")

def delete_reference(supabase: Client, reference_id: str):
    try:
        return supabase.table("external_references").delete().eq("reference_id", reference_id).execute().data[0]
    except Exception as e:
        raise Exception(f"Fehler beim Löschen der Referenz: {e}")


# ─── TASK HISTORY ────────────────────────────────────────────────────────────

def get_task_history(supabase: Client, task_id: str):
    try:
        return supabase.table("task_history").select("*").eq("task_id", task_id).order("completed_at", desc=True).execute().data
    except Exception as e:
        raise Exception(f"Fehler beim Laden der Historie: {e}")


# ─── DASHBOARD ───────────────────────────────────────────────────────────────

def get_dashboard_data(supabase: Client):
    try:
        return {
            "customers":        supabase.table("customers").select("*").execute().data,
            "services":         supabase.table("services").select("*").execute().data,
            "tasks":            supabase.table("tasks").select("*").execute().data,
            "task_history":     supabase.table("task_history").select("*").execute().data,
            "cust_services":    supabase.table("customer_services").select("*").execute().data,
        }
    except Exception as e:
        raise Exception(f"Fehler beim Laden der Dashboard-Daten: {e}")