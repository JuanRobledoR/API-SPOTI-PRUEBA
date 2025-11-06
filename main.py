import os
import spotipy
from spotipy.oauth2 import SpotifyClientCredentials
from fastapi import FastAPI, HTTPException

#pip install fastapi uvicorn spotipy
#export SPOTIPY_CLIENT_ID='Tu_Client_ID'
#export SPOTIPY_CLIENT_SECRET='Tu_Client_Secret'

#CLIENT_ID = 25cc72c68038426f9192994527a53bcf
#CLIENT_SECRET = 42940f807b904779ad446b079f29e35d

CLIENT_ID = os.environ.get('SPOTIPY_CLIENT_ID')
CLIENT_SECRET = os.environ.get('SPOTIPY_CLIENT_SECRET')

PLAYLIST_ID = '1BMKe5mi2SsJw7tQfSMmRq' 
#https://open.spotify.com/playlist/1BMKe5mi2SsJw7tQfSMmRq?si=4995c3e419de4bcd

# --- Inicialización de la App ---
app = FastAPI(
    title="API de Top Songs",
    description="Una API que se conecta a Spotify para obtener canciones de una playlist."
)

#Config spotipy
try:
    if not CLIENT_ID or not CLIENT_SECRET:
        raise ValueError("Error: SPOTIPY_CLIENT_ID y SPOTIPY_CLIENT_SECRET no están configurados.")
        
    auth_manager = SpotifyClientCredentials(client_id=CLIENT_ID, client_secret=CLIENT_SECRET)
    sp = spotipy.Spotify(auth_manager=auth_manager)
except Exception as e:
    print(f"Error al inicializar Spotipy: {e}")
    sp = None

# --- Endpoint ---
@app.get("/top-songs")
def get_top_songs():
    """
    Obtiene las canciones de la playlist configurada en Spotify.
    """
    if not sp:
        raise HTTPException(status_code=500, detail="Error en la configuración del servidor con Spotify")

    try:
        #Obtener los items de la playlist
        results = sp.playlist_items(PLAYLIST_ID, fields='items(track(name, artists(name)))')
        
        #Procesar los datos para que sean limpios
        songs = []
        for item in results['items']:
            track = item['track']
            if track:
                song_name = track['name']
                #Unir a todos los artistas si hay varios
                artist_names = ", ".join([artist['name'] for artist in track['artists']])
                songs.append({"song": song_name, "artist": artist_names})
        
        return {"playlist_id": PLAYLIST_ID, "tracks": songs}

    except spotipy.exceptions.SpotifyException as e:
        raise HTTPException(status_code=e.http_status, detail=f"Error de Spotify: {e.msg}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error interno del servidor: {str(e)}")

# 
if __name__ == "__main__":
    import uvicorn
    if not CLIENT_ID or not CLIENT_SECRET:
        print("Error: Debes configurar las variables de entorno SPOTIPY_CLIENT_ID y SPOTIPY_CLIENT_SECRET")
    else:
        print("Iniciando servidor en http://127.0.0.1:5000")
        uvicorn.run(app, host="127.0.0.1", port=8000)