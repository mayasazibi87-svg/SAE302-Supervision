import psutil
from pathlib import Path


cpu = psutil.cpu_percent(interval=1)

ram = psutil.virtual_memory().percent

disque = psutil.disk_usage(Path.home().anchor).percent


print("==============================")
print(" INFORMATIONS DE L'ORDINATEUR")
print("==============================")

print(f"CPU : {cpu} %")
print(f"RAM : {ram} %")
print(f"Disque : {disque} %")

print("==============================")
