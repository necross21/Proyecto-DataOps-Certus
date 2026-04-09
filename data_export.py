import pandas as pd
import os
import sys


def export_data():
    base_path = r"C:\Users\HECTOR HERNANI\Desktop\Analisis de datos\PIPELINE"
    input_file = os.path.join(base_path, "data_processed.pkl")
    output_file = os.path.join(base_path, "Reporte_Auditoria_Logistica.xlsx")

    print("--- FASE 3: GENERACION DE REPORTES ESTRATEGICOS ---")

    try:
        # 1. Cargar el dataframe procesado en el Stage 2
        df = pd.read_pickle(input_file)

        # 2. Exportar usando los nombres de columnas en MAYÚSCULAS (según Stage 2)
        with pd.ExcelWriter(output_file, engine='openpyxl') as writer:

            # Pestaña 1: Visibilidad Total
            df.to_excel(writer, sheet_name='Dashboard_General', index=False)

            # Pestaña 2: Auditoría de Errores (Filtros en MAYÚSCULAS)
            # Nota: Buscamos 'ALERTA_STOCK' y 'CUMPLIMIENTO_VMI'
            errores = df[
                (df['ALERTA_STOCK'] == 'SIN STOCK - ERROR') |
                (df['CUMPLIMIENTO_VMI'] == 'VIOLACION DE EXCLUSIVIDAD')
                ]
            errores.to_excel(writer, sheet_name='Auditoria_Violaciones', index=False)

            # Pestaña 3: Alerta de Cuellos de Botella (Capacidad)
            # Nota: Buscamos 'ESTADO_CAPACIDAD'
            sobrecarga = df[df['ESTADO_CAPACIDAD'] == 'SOBRECARGA']
            sobrecarga.to_excel(writer, sheet_name='Alertas_Capacidad_Saturada', index=False)

        print(f"EXITO: Reporte de Auditoria listo en {output_file}")

    except Exception as e:
        print("ERROR en Export: " + str(e))
        sys.exit(1)


if __name__ == "__main__":
    export_data()