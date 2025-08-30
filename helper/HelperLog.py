import os
from datetime import datetime, timedelta


class HelperLog:
    @staticmethod
    def limpar(pasta_logs="/app/example/logs", dias_retencao=7, todos_logs=False):
        """
        Remove arquivos de log mais antigos que o número de dias definidos,
        ou todos os logs se `todos_logs` for True.

        Args:
            pasta_logs (str): Caminho da pasta onde os logs estão armazenados.
            dias_retencao (int): Número de dias de retenção dos arquivos de log.
            todos_logs (bool): Se True, remove todos os arquivos de log.
        """
        if not os.path.exists(pasta_logs):
            return

        limite_data = datetime.now() - timedelta(days=dias_retencao)

        for arquivo in os.listdir(pasta_logs):
            caminho_completo = os.path.join(pasta_logs, arquivo)

            if os.path.isfile(caminho_completo):
                try:
                    if todos_logs:
                        os.remove(caminho_completo)
                        print(f"🧹 Log removido: {arquivo}")
                    else:
                        data_modificacao = datetime.fromtimestamp(
                            os.path.getmtime(caminho_completo)
                        )
                        if data_modificacao < limite_data:
                            os.remove(caminho_completo)
                            print(f"🧹 Log removido: {arquivo}")
                except Exception as e:
                    print(f"❌ Erro ao tentar remover {arquivo}: {e}")

    @staticmethod
    def registrar(mensagem, nivel="INFO", pasta_logs="/app/example/logs"):
        """
        Escreve uma mensagem de log em um arquivo com nome por data (formato: dmY-log.txt).
        Inclui emojis conforme o nível do log e formatação customizada.

        Args:
            mensagem (str): A mensagem que será registrada.
            nivel (str): O nível do log ('INFO', 'SUCCESS', 'WARNING', 'ERROR', etc.).
            pasta_logs (str): Pasta onde os arquivos de log serão salvos.
        """
        agora = datetime.now()
        nome_arquivo = agora.strftime("%d%m%Y") + "-log.txt"
        caminho_arquivo = os.path.join(pasta_logs, nome_arquivo)

        data_hora = agora.strftime("%Y-%m-%d %H:%M:%S")

        emojis = {
            "INFO": "ℹ️",
            "SUCCESS": "✅",
            "ERROR": "❌",
            "WARNING": "⚠️",
            "DEBUG": "🐞",
        }
        nivel_maiusculo = nivel.upper()
        emoji = emojis.get(nivel_maiusculo, "")

        linha_log = f"[{nivel_maiusculo} {emoji}] {data_hora}\n--- {mensagem}\n\n"

        os.makedirs(pasta_logs, exist_ok=True)

        with open(caminho_arquivo, "a", encoding="utf-8") as f:
            f.write(linha_log)
