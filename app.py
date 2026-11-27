from flask import Flask, render_template
import gspread
from google.oauth2.service_account import Credentials
import pandas as pd
from datetime import datetime
import urllib.request

app = Flask(__name__)

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets.readonly",
    "https://www.googleapis.com/auth/drive.readonly"
]
creds = Credentials.from_service_account_file("credentials.json", scopes=SCOPES)
client = gspread.authorize(creds)

try:
    IP_PUBLICA = urllib.request.urlopen('https://checkip.amazonaws.com').read().decode('utf8').strip()
except:
    IP_PUBLICA = "100.54.22.157"

@app.route('/')
def index():
    sheet = client.open("LabFinal_Data_Delacruz").sheet1
    filas = sheet.get_all_values()

    df = pd.DataFrame(filas[2:], columns=filas[1])
    df['Precio_Unitario'] = pd.to_numeric(df['Precio_Unitario'])
    df['Cantidad'] = pd.to_numeric(df['Cantidad'])

    total_registros = len(df)
    promedio_num = round(df['Precio_Unitario'].mean(), 2)
    suma_total = round(df['Cantidad'].sum(), 2)
    agrupacion = df.groupby('Categoria')['Cantidad'].sum().to_dict()

    data = df.to_dict(orient='records')
    hora_ejecucion = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    return render_template(
        'index.html',
        registros=data,
        columnas=df.columns.tolist(),
        total=total_registros,
        promedio=promedio_num,
        suma=suma_total,
        agrupacion=agrupacion,
        ip_ec2=IP_PUBLICA,
        hora=hora_ejecucion
    )

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)