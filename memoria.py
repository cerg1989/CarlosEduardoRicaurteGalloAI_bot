from tinydb import TinyDB, Query

db = TinyDB("memoria.json")
usuarios = Query()

def obtener(chat_id):
    dato = db.get(usuarios.chat_id == chat_id)
    if dato:
        return dato["historial"]
    return []

def guardar(chat_id, historial):
    db.upsert(
        {
            "chat_id": chat_id,
            "historial": historial[-10:]
        },
        usuarios.chat_id == chat_id
    )

def borrar(chat_id):
    db.remove(usuarios.chat_id == chat_id)

