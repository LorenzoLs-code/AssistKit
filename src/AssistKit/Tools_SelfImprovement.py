from Tool_Register import Registry
SelfImprovement_Registry = Registry()

# TOOLS

# \/== in progress
@EverydayUtilities_Registry.register(level=0)
def create_note(registry, heading:str, content:str, category:str, kwagrs**):

    conn = sqlite3.connect("memory.db")
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS notes (
            heading TEXT PRIMARY KEY AUTOINCREMENT,
            content TEXT
        )
    """)

    cursor.execute("INSERT INTO notes (heading, content) VALUES (?, ?)", (heading, content))
    conn.commit()

  
    
    categorys = registry.getAttributes("Note_Categorys")
    if category not in categorys:
        categorys.append(category)
      
    categorys = registry.setAttributes(Note_Categorys=categorys)
    registry.addSystemPromtLiveExtension(heading="Note Categorys", content="\n- ".join(f"{c}" for c in categorys))
    
