import csv

# Ruta del archivo
FILENAME = 'company_names.csv'

# Leer los nombres existentes
with open(FILENAME, mode='r', encoding='utf-8') as infile:
    reader = csv.reader(infile)
    rows = list(reader)

# Encerrar los nombres entre comillas (excepto encabezado)
header = rows[0]
data = [[f'"{row[0].strip()}"'] for row in rows[1:]]

# Escribir todo de nuevo en el mismo archivo
with open(FILENAME, mode='w', newline='', encoding='utf-8') as outfile:
    writer = csv.writer(outfile)
    writer.writerow(header)  # escribir encabezado
    writer.writerows(data)   # escribir nombres con comillas
