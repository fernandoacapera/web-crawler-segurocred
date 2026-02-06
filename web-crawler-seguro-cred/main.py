#"C:\Program Files\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9222 --user-data-dir="C:\selenium\ChromeProfile" --kiosk-printing --disable-print-preview

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import os
import pandas as pd

# --- CONFIGURAÇÕES ---
caminho_download = r"Z:\CCO\USUÁRIOS\FERNANDO\pdfs"
if not os.path.exists(caminho_download):
    os.makedirs(caminho_download)

options = Options()
options.add_experimental_option("debuggerAddress", "127.0.0.1:9222")
driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)

wait = WebDriverWait(driver, 30)

def esperar_e_renomear_pdf(caminho_dir, novo_nome_placa):
    """Aguarda o surgimento de um novo PDF e renomeia para a placa."""
    print(f"Aguardando download para a placa {novo_nome_placa}...")
    
    # Lista arquivos antes do download para identificar o novo
    arquivos_antes = set(os.listdir(caminho_dir))
    
    # Loop para esperar o novo arquivo (timeout de 30s)
    for _ in range(30):
        time.sleep(1)
        arquivos_depois = set(os.listdir(caminho_dir))
        novos_arquivos = arquivos_depois - arquivos_antes
        
        if novos_arquivos:
            # Pega o arquivo que apareceu
            arquivo_original = list(novos_arquivos)[0]
            # Verifica se não é um arquivo temporário (.crdownload)
            if not arquivo_original.endswith('.crdownload'):
                caminho_antigo = os.path.join(caminho_dir, arquivo_original)
                caminho_novo = os.path.join(caminho_dir, f"{novo_nome_placa}.pdf")
                
                # Se já existir um arquivo com esse nome, remove para não dar erro
                if os.path.exists(caminho_novo):
                    os.remove(caminho_novo)
                
                try:
                    os.rename(caminho_antigo, caminho_novo)
                    print(f"Sucesso: {novo_nome_placa}.pdf salvo!")
                    return True
                except Exception as e:
                    print(f"Erro ao renomear: {e}")
                    return False
    return False

# --- PROCESSO PRINCIPAL ---
df = pd.read_excel('excel/Placass.xlsx')
placas = df['Placa'].tolist()

# Filtra o que já foi feito para não repetir
placas_para_processar = [p for p in placas if not os.path.exists(os.path.join(caminho_download, f"{p}.pdf"))]

print(f"Total a processar: {len(placas_para_processar)}")

for placa in placas_para_processar:
    try:
        print(f'\nProcessando Placa: {placa}')
        driver.get("https://sistema.segurocred.com.br/index.php") # Garante que volta ao início se necessário
        
        # Navegação
        wait.until(EC.element_to_be_clickable((By.XPATH, "/html/body/div[4]/ul/li[5]/a"))).click()
        time.sleep(2)
        
        wait.until(EC.element_to_be_clickable((By.XPATH, '//*[@id="li_171"]/a'))).click()
        
        # Input da Placa
        input_restricao = wait.until(EC.presence_of_element_located((By.XPATH, '//*[@id="placa"]')))
        input_restricao.clear()
        input_restricao.send_keys(placa)

        # Pesquisar
        driver.find_element(By.XPATH, '//*[@id="button_pesquisar"]').click()
        
        # Clique no botão imprimir (que com as flags do Chrome vai salvar direto)
        botao_imprimir = wait.until(EC.element_to_be_clickable((By.XPATH, '//*[@id="pesquisa_1"]/div/div[1]/a')))
        botao_imprimir.click()

        # Chama a função para monitorar a pasta e renomear
        sucesso = esperar_e_renomear_pdf(caminho_download, placa)
        
        if sucesso:
            # Clica em nova consulta apenas se terminou o download
            try:
                nova_consulta = driver.find_element(By.XPATH, '//*[@id="titulo-formulario"]/button')
                nova_consulta.click()
            except:
                pass 
                
    except Exception as e:
        print(f"Erro ao processar placa {placa}: {e}")
        continue

print("\n--- Processo Finalizado ---")