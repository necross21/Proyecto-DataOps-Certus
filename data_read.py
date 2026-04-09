import pandas as pd
import os
import sys


def read_data():
    base_path = r"C:\Users\HECTOR HERNANI\Desktop\Analisis de datos\PIPELINE"
    archivo_excel = os.path.join(base_path, "Supply chain logistics problem.xlsx")
    print("--- FASE 1: LECTURA COMPLETA DE 7 TABLAS ---")

    try:
        if not os.path.exists(archivo_excel):
            print("Error: No existe el Excel.")
            sys.exit(1)

        # Leemos todas las pestañas necesarias para la problematica
        xls = pd.ExcelFile(archivo_excel)

        orders = pd.read_excel(xls, sheet_name="OrderList")
        freight = pd.read_excel(xls, sheet_name="FreightRates")
        costs = pd.read_excel(xls, sheet_name="WhCosts")
        capacities = pd.read_excel(xls, sheet_name="WhCapacities")
        stock = pd.read_excel(xls, sheet_name="ProductsPerPlant")
        vmi = pd.read_excel(xls, sheet_name="VmiCustomers")

        # Guardado de los 6 archivos temporales (.pkl)
        orders.to_pickle(os.path.join(base_path, "temp_orders.pkl"))
        freight.to_pickle(os.path.join(base_path, "temp_freight.pkl"))
        costs.to_pickle(os.path.join(base_path, "temp_costs.pkl"))
        capacities.to_pickle(os.path.join(base_path, "temp_capacities.pkl"))
        stock.to_pickle(os.path.join(base_path, "temp_stock.pkl"))
        vmi.to_pickle(os.path.join(base_path, "temp_vmi.pkl"))

        print("EXITO: Las 7 tablas han sido integradas y preparadas.")
    except Exception as e:
        print(f"ERROR en READ: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    read_data()