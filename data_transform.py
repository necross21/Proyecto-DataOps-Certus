import pandas as pd
import numpy as np
import os
import sys
import warnings

# Silenciamos advertencias de versiones de Pandas para un log de Jenkins limpio
warnings.filterwarnings("ignore")


def limpiar_y_convertir_num(df, col):
    col_real = next((c for c in df.columns if c.upper() == col.upper()), None)
    if col_real:
        temp = df[col_real].astype(str).str.replace(",", ".").str.replace(r"[^0-9.-]", "", regex=True)
        df[col_real] = pd.to_numeric(temp, errors="coerce").fillna(0)
    return df


def transform_data():
    base_path = r"C:\Users\HECTOR HERNANI\Desktop\Analisis de datos\PIPELINE"
    print("--- FASE 2: TRANSFORMACION LOGISTICA (CERTUS) ---")

    try:
        # 1. Carga de las 7 dimensiones
        orders = pd.read_pickle(os.path.join(base_path, "temp_orders.pkl"))
        costs = pd.read_pickle(os.path.join(base_path, "temp_costs.pkl"))
        freight = pd.read_pickle(os.path.join(base_path, "temp_freight.pkl"))
        capacities = pd.read_pickle(os.path.join(base_path, "temp_capacities.pkl"))
        stock = pd.read_pickle(os.path.join(base_path, "temp_stock.pkl"))
        vmi = pd.read_pickle(os.path.join(base_path, "temp_vmi.pkl"))

        # NORMALIZACIÓN: Mayúsculas y quitar espacios en blanco
        for d in [orders, costs, freight, capacities, stock, vmi]:
            d.columns = d.columns.str.strip().str.upper()
            obj_cols = d.select_dtypes(['object']).columns
            d[obj_cols] = d[obj_cols].apply(lambda x: x.str.strip().str.upper() if hasattr(x, 'str') else x)

        # 2. LIMPIEZA DE NÚMEROS
        orders = limpiar_y_convertir_num(orders, "WEIGHT")
        orders = limpiar_y_convertir_num(orders, "UNIT QUANTITY")
        costs = limpiar_y_convertir_num(costs, "COST/UNIT")
        freight = limpiar_y_convertir_num(freight, "RATE")

        # 3. CRUCE DE ALMACENAJE (PLANT CODE -> WH)
        df = pd.merge(orders, costs, left_on="PLANT CODE", right_on="WH", how="left")
        df["COSTO_ALMACENAJE"] = (df["UNIT QUANTITY"] * df.get("COST/UNIT", 0)).round(2)

        # 4. CRUCE DE FLETES (REGLA ESPECIAL V44_3 / CRF)
        print("INFO: Aplicando cruce de fletes y regla para V44_3 (Descontinuado/CRF)...")

        df = pd.merge(df, freight,
                      left_on=['CARRIER', 'ORIGIN PORT', 'DESTINATION PORT', 'SERVICE LEVEL'],
                      right_on=['CARRIER', 'ORIG_PORT_CD', 'DEST_PORT_CD', 'SVC_CD'],
                      how='left', suffixes=('', '_F'))

        # APLICACIÓN DE REGLA DE NEGOCIO V44_3
        mask_crf = (df['CARRIER'] == 'V44_3') | (df['SERVICE LEVEL'] == 'CRF')
        df.loc[mask_crf, 'RATE'] = 0.0
        df.loc[mask_crf, 'MODE_DSC'] = 'CUSTOMER ARRANGED (CRF)'

        df['RATE'] = df['RATE'].fillna(0)
        df['MODE_DSC'] = df['MODE_DSC'].fillna('NOT SPECIFIED')

        # Cálculo de costos finales
        df["COSTO_ENVIO"] = (df["RATE"] * df["WEIGHT"]).round(2)
        df["COSTO_LOGISTICO_TOTAL"] = (df["COSTO_ALMACENAJE"].fillna(0) + df["COSTO_ENVIO"]).round(2)

        # 5. RESTRICCIONES DE STOCK
        df = pd.merge(df, stock, on=["PLANT CODE", "PRODUCT ID"], how="left", indicator="_STOCK_CHECK")
        df["ALERTA_STOCK"] = np.where(df["_STOCK_CHECK"] == "BOTH", "CON STOCK", "SIN STOCK - ERROR")

        # 6. CRUCE VMI
        df = pd.merge(df, vmi,
                      left_on=["CUSTOMER", "PLANT CODE"],
                      right_on=["CUSTOMERS", "PLANT CODE"],
                      how="left", indicator="_VMI_CHECK")
        df["CUMPLIMIENTO_VMI"] = np.where(df["_VMI_CHECK"] == "BOTH", "CUMPLE", "VIOLACION DE EXCLUSIVIDAD")

        # 7. CAPACIDAD
        df = pd.merge(df, capacities, left_on="PLANT CODE", right_on="PLANT ID", how="left")
        carga_planta = df.groupby("PLANT CODE")["UNIT QUANTITY"].transform("sum")
        df["ESTADO_CAPACIDAD"] = np.where(carga_planta > df.get("DAILY CAPACITY", 0), "SOBRECARGA", "OPERACION NORMAL")

        # --- NUEVO: FILTRO DE COLUMNAS PARA EL REPORTE FINAL ---
        print("INFO: Limpiando columnas innecesarias para el reporte final...")
        columnas_finales = [
            'ORDER ID', 'ORDER DATE', 'ORIGIN PORT', 'CARRIER', 'SERVICE LEVEL',
            'CUSTOMER', 'PRODUCT ID', 'PLANT CODE', 'DESTINATION PORT',
            'UNIT QUANTITY', 'WEIGHT', 'COSTO_ALMACENAJE', 'RATE',
            'MODE_DSC', 'COSTO_ENVIO', 'COSTO_LOGISTICO_TOTAL',
            'ALERTA_STOCK', 'CUMPLIMIENTO_VMI', 'ESTADO_CAPACIDAD'
        ]

        # Solo mantenemos las columnas que realmente necesitamos ver
        df = df[[c for c in columnas_finales if c in df.columns]]

        # Guardar resultado maestro
        df.to_pickle(os.path.join(base_path, "data_processed.pkl"))
        print("EXITO: Inteligencia de negocio aplicada y reporte limpio. Pipeline listo.")

    except Exception as e:
        print("ERROR en Transform: " + str(e))
        sys.exit(1)


if __name__ == "__main__":
    transform_data()