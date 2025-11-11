import os
import requests
from bs4 import BeautifulSoup
import pandas as pd

# ========================
# Configuración de rutas
# ========================
# Directorio del script (modules/)
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

# Directorio del proyecto (un nivel arriba de 'modules')
PROJECT_DIR = os.path.dirname(SCRIPT_DIR)

# Carpeta donde se guardarán todos los CSVs
DATA_DIR = os.path.join(PROJECT_DIR, 'data')

# Crear carpeta 'data' si no existe
os.makedirs(DATA_DIR, exist_ok=True)

# User-Agent para evitar bloqueos
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0 Safari/537.36'
}

def scrape_and_save(url, process_func, filename, timeout=15):
    """Función reutilizable para scraping y guardado en DATA_DIR."""
    try:
        resp = requests.get(url, headers=headers, timeout=timeout)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.content, 'lxml')
        tables = soup.find_all('table')
        df_list = pd.read_html(str(tables))
        df = process_func(df_list, tables)
        
        # Guardar en la carpeta 'data' del proyecto
        filepath = os.path.join(DATA_DIR, filename)
        df.to_csv(filepath, index=False)
        print(f"Guardado: {filepath}")
        return df
    except Exception as e:
        print(f"Error procesando {url}: {e}")
        return None

# ========================
# Funciones de procesamiento
# ========================

def process_distribucion_ingreso_databank(df_list, _):
    fila = df_list[20].iloc[1].tolist()
    fila[-1] = 13
    df = df_list[47].copy()
    df.columns = fila
    df.drop(index=0, inplace=True)
    df.drop(columns=df.columns[13], inplace=True)
    df.columns = ['Pais'] + list(df.columns[1:])
    return df

def process_distribucion_ingreso_wdi(df_list, _):
    df = df_list[2].copy()
    df.columns = [
        'Pais', 'Reference Year', 'Gini Index', 'Lowest 10%', 'Lowest 20%',
        'Second 20%', 'Third 20%', 'Fourth 20%', 'Highest 20%', 'Highest 10%'
    ]
    return df

def process_pobreza(df_list, _):
    fila = df_list[20].iloc[1].tolist()
    fila[-1] = 13
    df = df_list[47].copy()
    df.columns = fila
    df.drop(index=0, inplace=True)
    df.drop(columns=df.columns[13], inplace=True)
    df.columns = ['Pais'] + list(df.columns[1:])
    return df

def process_participacion_educacion(df_list, _):
    df = df_list[2].copy()
    df.columns = [
        'Pais',
        'Preprimary_2015_%_of_relevant_age_group', 'Preprimary_2022_%_of_relevant_age_group',
        'Primary_2015_%_of_relevant_age_group', 'Primary_2022_%_of_relevant_age_group',
        'Secondary_2015_%_of_relevant_age_group', 'Secondary_2022_%_of_relevant_age_group',
        'Tertiary_2015_%_of_relevant_age_group', 'Tertiary_2022_%_of_relevant_age_group',
        'Primary_school_age_male_2015_out_of_school', 'Primary_school_age_male_2022_out_of_school',
        'Primary_school_age_female_2015_out_of_school', 'Primary_school_age_female_2022_out_of_school'
    ]
    return df

def process_mortalidad(df_list, _):
    df = df_list[2].copy()
    df.columns = [
        'Pais',
        'Life_expectancy_at_birth_1990', 'Life_expectancy_at_birth_2023',
        'Neonatal_mortality_rate_1990', 'Neonatal_mortality_rate_2023',
        'Infant_mortality_rate_1990', 'Infant_mortality_rate_2023',
        'Under_five_mortality_rate_total_1990', 'Under_five_mortality_rate_total_2023',
        'Under_five_mortality_rate_male_2023', 'Under_five_mortality_rate_female_2023',
        'Adult_mortality_rate_male_2017_22', 'Adult_mortality_rate_female_2017_22'
    ]
    return df

def process_urbanidad(df_list, _):
    df = df_list[2].copy()
    df.columns = [
        'Pais',
        'UrbanPop_thousands_2002', 'UrbanPop_thousands_2022',
        'UrbanPop_pctTotal_2002', 'UrbanPop_pctTotal_2022',
        'UrbanPop_growth_2002', 'UrbanPop_growth_2022',
        'PopAgglo1M_pctTotal_2002', 'PopAgglo1M_pctTotal_2022',
        'PopLargestCity_pctUrban_2002', 'PopLargestCity_pctUrban_2022',
        'Sanitation_Rural_2002', 'Sanitation_Rural_2022',
        'Sanitation_Urban_2002', 'Sanitation_Urban_2022'
    ]
    return df

# ========================
# Ejecución principal
# ========================
if __name__ == "__main__":
    print(f"Guardando datos en: {DATA_DIR}\n")
    
    import json

    # === CARGA EL JSON QUE GENERAMOS ANTES ===
    with open("../data/wdi_links.json", "r", encoding="utf-8") as f:
        links = json.load(f)

    # === DICCIONARIO DE FUNCIONES (importa automáticamente) ===
    funciones = {
        "Distribution of income": process_distribucion_ingreso_wdi,
        "Participation in education": process_participacion_educacion,
        "Mortality": process_mortalidad,
        "Urbanization": process_urbanidad,
        # Si tienes más, agrégalas aquí
    }

    for tema, link in links.items():
        if tema not in funciones:
            print(f"No hay función de procesamiento para el tema: {tema}. Saltando...")
            continue
        scrape_and_save(
            url=link,
            process_func=funciones[tema],
            filename=f"{tema.replace(' ', '_').lower()}.csv",
            timeout=15
        )
        print(tema,link)


    scrape_and_save(
        url='https://databank.worldbank.org/reports.aspx?source=2&series=SI.POV.NAHC,SI.POV.NAGP',
        process_func=process_pobreza,
        filename='pobreza.csv',
        timeout=1000
    ) 

    print("\nTodos los archivos han sido generados en la carpeta 'data/'.") 