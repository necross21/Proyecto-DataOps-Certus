pipeline {
    agent any

    environment {
        // Mantenemos la ruta de tu Python porque es la de tu sistema
        PYTHON_APP = "C:\\Users\\HECTOR HERNANI\\AppData\\Local\\Python\\bin\\python.exe"
        // CAMBIO CLAVE: Usamos el Workspace de Jenkins (donde se descarga de GitHub)
        PROJECT_DIR = "${WORKSPACE}"
    }

    stages {
        stage('1. READ (Lectura)') {
            steps {
                // Ejecuta el script desde la carpeta donde Jenkins descargó todo
                bat """ "${PYTHON_APP}" "${PROJECT_DIR}\\data_read.py" """
            }
        }

        stage('2. TRANSFORM (Procesamiento)') {
            steps {
                bat """ "${PYTHON_APP}" "${PROJECT_DIR}\\data_transform.py" """
            }
        }

        stage('3. EXPORT (Reporte)') {
            steps {
                bat """ "${PYTHON_APP}" "${PROJECT_DIR}\\data_export.py" """
            }
        }
    }

    post {
        success {
            mail to: 'hectorhernanichalco@gmail.com',
                 subject: "PROYECTO CERTUS: Pipeline Exitoso - Hector Hernani",
                 body: """Notificacion de Sistema:
                 
El proceso ETL de Logistica ha finalizado correctamente desde GitHub.
- Los datos fueron descargados del repositorio, procesados y exportados.
- El reporte Excel se encuentra disponible en el Workspace de Jenkins.

Estado: COMPLETADO."""
        }
        
        failure {
            mail to: 'hectorhernanichalco@gmail.com',
                 subject: "PROYECTO CERTUS: Error en Pipeline",
                 body: """Notificacion de Sistema:
                 
Se ha detectado un error en la ejecucion del Pipeline desde GitHub.
Por favor, revisar que todos los archivos (.py y Excel) esten subidos al repositorio.

Estado: FALLIDO."""
        }
    }
}