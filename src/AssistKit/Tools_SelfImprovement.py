from Tool_Register import Registry
SelfImprovement_Registry = Registry()

db_file = "memory.db"
@EverydayUtilities_Registry.onStart()
def init_tabel():
    conn = sqlite3.connect(db_file)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS notes (
            heading TEXT PRIMARY KEY AUTOINCREMENT,
            category TEXT,
            content TEXT
        )
    """)
# TOOLS

# \/== in progress
@EverydayUtilities_Registry.register(level=)
def create_note(registry, heading:str, content:str, category:str, kwagrs**):
    conn = sqlite3.connect(db_file)
    cursor = conn.cursor()

    cursor.execute("INSERT INTO notes (heading, category, content) VALUES (?, ?, ?)", (heading, category, content,))
    conn.commit()
    
    conn.close()
    
    
    categorys = registry.getAttributes("Note_Categorys")
    if category not in categorys:
        categorys.append(category)
      
    categorys = registry.setAttributes(Note_Categorys=categorys)
    registry.addSystemPromtLiveExtension(heading="Note Categorys", content="\n- ".join(f"{c}" for c in categorys))

@EverydayUtilities_Registry.register(level=)
def delete_note(registry, heading:str, category:str, kwagrs**):
    conn = sqlite3.connect(db_file)
    cursor = conn.cursor()
    
    cursor.execute("DELETE FROM notes WHERE heading = ? AND category = ?", (heading, category,))
    conn.commit()

    cursor.execute("SELECT 1 FROM notes WHERE category = ? LIMIT 1", (category,))
    exists = cursor.fetchone() is not None
    
    conn.close()
    
    if not exists:
        categorys = registry.getAttributes("Note_Categorys")
        categorys.pop(category)
        categorys = registry.setAttributes(Note_Categorys=categorys)

def get_notes(registry, category:str, kwagrs**) -> str:
    conn = sqlite3.connect(db_file)
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM notes WHERE category = ?", (category,))
    results = [f"{heading} - {content}" for heading, content in cursor.fetchall()]

    conn.close()

    return "\n".join(results)


    
