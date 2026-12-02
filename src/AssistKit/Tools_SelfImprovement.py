from Tool_Register import Registry
SelfImprovement_Registry = Registry()

import sqlite3

db_file = "memory.db"
@SelfImprovement_Registry.onStart()
def init_tabel():
    conn = sqlite3.connect(db_file)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS notes (
            heading TEXT PRIMARY KEY,
            category TEXT,
            content TEXT
        )
    """)
    conn.commit()
    
    cursor.execute("SELECT DISTINCT category FROM notes")
    categories = [row[0] for row in cursor.fetchall() if row[0]]

    conn.close()

    SelfImprovement_Registry.setAttributes(Note_Categorys=categories)
    if categories:
        SelfImprovement_Registry.addSystemPromtLiveExtension(
            heading="Note Categorys",
            content="\n".join(f"- {c}" for c in categories),
        )

    
# TOOLS

# \/== in progress
@SelfImprovement_Registry.register(level=)
def create_note(registry, heading:str, content:str, category:str, **kwargs):
    heading  = heading .strip().capitalize()
    category = category.strip().capitalize()
    
    conn = sqlite3.connect(db_file)
    cursor = conn.cursor()

    cursor.execute("INSERT OR REPLACE INTO notes (heading, category, content) VALUES (?, ?, ?)", (heading, category, content,))
    conn.commit()
    
    conn.close()
    
    
    categories = registry.getAttributes("Note_Categorys") or []
    if category not in categories:
        categories.append(category)
        registry.setAttributes(Note_Categorys=categories)
        registry.addSystemPromtLiveExtension(
            heading="Note Categorys",
            content="\n".join(f"- {c}" for c in categories),
    )

@SelfImprovement_Registry.register(level=)
def delete_note(registry, heading:str, category:str, **kwargs):
    heading  = heading .strip().capitalize()
    category = category.strip().capitalize()
    
    conn = sqlite3.connect(db_file)
    cursor = conn.cursor()
    
    cursor.execute("DELETE FROM notes WHERE heading = ? AND category = ?", (heading, category,))
    conn.commit()

    cursor.execute("SELECT 1 FROM notes WHERE category = ? LIMIT 1", (category,))
    exists = cursor.fetchone() is not None
    
    conn.close()
    
    if not exists:
        categories = registry.getAttributes("Note_Categorys") or []
        if category in categories:
            categories.remove(category)
            registry.setAttributes(Note_Categorys=categories)
            registry.delSystemPromtLiveExtension("Note Categorys")
            if categories:
                registry.addSystemPromtLiveExtension(
                    heading="Note Categorys",
                    content="\n".join(f"- {c}" for c in categories),
                )

@SelfImprovement_Registry.register(level=)
def get_notes(registry, category:str, **kwargs) -> str:
    category = category.strip().capitalize()
    
    conn = sqlite3.connect(db_file)
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM notes WHERE category = ?", (category,))
    results = [f"{heading} - {content}" for heading, category,  content in cursor.fetchall()]

    conn.close()

    return "\n".join(results)


    
