import sounddevice as sd
from scipy.io.wavfile import write
import speech_recognition as sr
import tempfile, os
import random
import webbrowser
from googletrans import Translator

SRATE = 16000     # tasa de muestreo
DUR = 5           # segundos

print("Grabando... habla ahora!")
audio = sd.rec(int(DUR*SRATE), samplerate=SRATE, channels=1, dtype='int16')
sd.wait()
print("Listo, procesando...")

# guarda a WAV temporal
tmp_wav = tempfile.mktemp(suffix=".wav")
write(tmp_wav, SRATE, audio)

# reconoce con SpeechRecognition
r = sr.Recognizer()
with sr.AudioFile(tmp_wav) as source:
    data = r.record(source)

try:
    texto = r.recognize_google(data, language="es-ES")
    print("Dijiste:", texto)

    texto_lower = texto.lower()

    if "chiste" in texto_lower or "cuentame un chiste" in texto_lower:
        chistes = [
            "¿Por qué el libro de matemáticas estaba triste? Porque tenía demasiados problemas.",
            "—Doctor, tengo todo el cuerpo cubierto de pelo. —¿Qué padezco? —Padece un osito.",
            "¿Qué hace una abeja en el gimnasio? ¡Zum-ba!",
            "¿Por qué los pájaros no usan Facebook? Porque ya tienen Twitter.",
            "¿Qué le dice un semáforo a otro? No me mires, que me estoy cambiando."
        ]

        print("Chiste:", random.choice(chistes))

    elif "traduce" in texto_lower or "traducir" in texto_lower:
        traductor = Translator()

        if "al inglés" in texto_lower:
            dest = "en"
        elif "al español" in texto_lower:
            dest = "es"
        else:
            dest = "en" 

        frase = texto_lower.replace("traduce", "").replace("traducir", "")
        frase = frase.replace("al inglés", "").replace("al español", "").strip()

        traduccion = traductor.translate(frase, dest=dest)
        print("Traducción:", traduccion.text)

    elif "youtube" in texto_lower or "reproduce" in texto_lower:
        consulta = texto_lower.replace("reproduce", "")
        consulta = consulta.replace("en youtube", "").strip()
        url = f"https://www.youtube.com/results?search_query={consulta}"
        print(f"Buscando en YouTube: {consulta}")
        webbrowser.open(url)
        
    elif ("vuelo a" in texto_lower) or ("vuelos a" in texto_lower) or ("tiquete a" in texto_lower) or ("tiquetes a" in texto_lower):

        try:
            partes = texto_lower.split(" a ")
            destino = partes[1].strip()
        except:
            destino = ""

        if destino:
            destino_url = destino.replace(" ", "+")
            print(f"Buscando vuelos a {destino.capitalize()}...")

            url = f"https://www.google.com/travel/flights?q=Flights+to+{destino_url}"
            webbrowser.open(url)
        else:
            print("No pude detectar el destino. Di algo como: 'vuelo a Madrid'.")


    else:
        print("No es un comando especial. Repite por favor")

except sr.UnknownValueError:
    print("No se entendió el audio.")
except sr.RequestError as e:
    print("Error:", e)
finally:
    if os.path.exists(tmp_wav):
        os.remove(tmp_wav)
