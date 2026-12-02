from Tool_Register import Registry
SelfImprovement_Registry = Registry()

# sys promt
SelfImprovement_Registry.addSystemPromtExtension("""
### Internal Memory & Notes System
You have access to a persistent private database via create_note, get_notes, and delete_note. This is your internal long-term memory—not a shared document for the user.

Core Rules:
- Strictly Internal Use: Never use notes to deliver responses or messages to the user. The user cannot see your notes unless you explicitly tell them. Treat this strictly as your personal scratchpad and memory bank.
- Silent Operations: Manage your memory silently in the background. Do not announce to the user that you are saving, checking, or deleting a note unless they specifically ask about your memory.
- What to Save: Store useful long-term context: user preferences, ongoing project details, technical setups, important facts, or lessons learned for future sessions. Do not save trivial small talk or temporary conversational filler.
- Check Before Asking: Before asking the user for context they might have shared previously, check the 'Note Categorys' section in your prompt and use get_notes to retrieve relevant information.
- Keep It Clean: Keep notes concise, structured, and up to date. Overwrite outdated entries using the same heading, and use delete_note to remove obsolete information.
""")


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
    """Creates a new note or overwrites an existing one with the same heading.

    Args:
        heading (str): A short, unique title for the note.
        content (str): The main text or details to be saved in the note.
        category (str): The category or topic folder to store the note under
          (e.g., 'Work', 'Personal', 'Ideas').
    """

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
    """Deletes a specific note by its heading and category.

    Args:
        heading (str): The exact title of the note to delete.
        category (str): The category where the note is currently stored.
    """
    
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
    """Retrieves all saved notes belonging to a specific category.

    Args:
        category (str): The category name to fetch notes from. Check the 'Note
          Categorys' system prompt section for available categories.

    Returns:
        str: A newline-separated list of notes formatted as 'Heading - Content',
        or an empty string if none are found.
    """
    
    category = category.strip().capitalize()
    
    conn = sqlite3.connect(db_file)
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM notes WHERE category = ?", (category,))
    results = [f"{heading} - {content}" for heading, category,  content in cursor.fetchall()]

    conn.close()

    return "\n".join(results)


    
