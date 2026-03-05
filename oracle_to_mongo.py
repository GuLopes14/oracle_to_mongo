import oracledb
from pymongo import MongoClient
import json
import os

conn_oracle = oracledb.connect(
    user="RM555627",
    password="fiap#2024",
    dsn="oracle.fiap.com.br:1521/ORCL"
)
cursor = conn_oracle.cursor()

client = MongoClient("mongodb://localhost:27017/")
db = client["db_motos"]
colecao = db["motos"]

cursor.execute("SELECT id_moto FROM Moto")
motos = cursor.fetchall()

for (id_moto,) in motos:
    print(f"Processando moto {id_moto}...")

    result = cursor.var(oracledb.DB_TYPE_CLOB)

    cursor.execute("""
        BEGIN
            :result := pkg_motos.fn_relacional_para_json(:id_moto);
        END;
    """, result=result, id_moto=id_moto)

    json_clob = result.getvalue()
    if json_clob is None:
        print(f"Moto {id_moto} retornou NULL.")
        continue

    try:
        data = json.loads(json_clob.read())
        colecao.insert_one(data)
        print(f"Moto {id_moto} inserida no MongoDB.")
        # Remover o campo _id se existir
        if "_id" in data:
            del data["_id"]
        filename = f"moto_{id_moto}.json"
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f"Arquivo {filename} salvo localmente.")
    except Exception as e:
        print(f"Erro ao inserir moto {id_moto}: {e}")

cursor.close()
conn_oracle.close()
client.close()

print("Exportação completa!")
