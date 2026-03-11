import os
from datetime import datetime
from dotenv import load_dotenv
import google.generativeai as genai

# Importamos tu conexión a la base de datos de Lummia
from src.config.db import get_mongodb_db

# 1. Cargar variables de entorno y configurar Gemini
load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel('gemini-1.5-flash')

def enviar_mensaje_y_guardar(usuario_id, mensaje_usuario):
    """
    Envía un mensaje a Gemini y guarda la conversación en MongoDB.
    """
    try:
        # 2. Generar la respuesta con Gemini
        respuesta_gemini = model.generate_content(mensaje_usuario)
        texto_respuesta = respuesta_gemini.text

        # 3. Conectar a MongoDB Atlas
        db = get_mongodb_db()
        
        if db is not None:
            # Creamos o conectamos a la colección 'chat_history'
            collection = db['chat_history']
            
            # Preparamos el documento a guardar
            interaccion = {
                "usuario_id": usuario_id,
                "mensaje_usuario": mensaje_usuario,
                "respuesta_bot": texto_respuesta,
                "timestamp": datetime.now(),
                "plataforma": "Lummia Platform"
            }
            
            # Insertamos en la base de datos
            collection.insert_one(interaccion)
            print("Interacción guardada en MongoDB exitosamente.")
        else:
            print("Advertencia: No se pudo conectar a MongoDB. La respuesta no se guardó.")

        return texto_respuesta

    except Exception as e:
        error_msg = f"Error en el chat: {e}"
        print(error_msg)
        return error_msg

# --- Prueba del servicio ---
if __name__ == "__main__":
    print("Iniciando servicio de chat...")
    
    # Simulamos un usuario y un mensaje
    id_prueba = "user_001"
    mi_mensaje = "¿Cuáles son las ventajas de usar MongoDB con Python?"
    
    respuesta = enviar_mensaje_y_guardar(id_prueba, mi_mensaje)
    
    print("\n--- Respuesta de Gemini ---")
    print(respuesta)