import serial
import time
from serial.serialutil import SerialException

# --- CONFIGURAÇÕES ---
# 1. SUBSTITUA PELA PORTA COM DO SEU CH340!
PORTA_SERIAL = 'COM3' 
BAUD_RATE = 115200
TIMEOUT_LEITURA = 1  # Tempo de espera por resposta (em segundos)

# Comando de Wake Up para o PN532 em modo HSU/UART
# Sequência: 0x55 0x55... (Preamble) + Sincronização + Comando (GetFirmwareVersion) + Checksum
# Usaremos uma sequência de Wake Up simplificada, mais longa e confiável, recomendada para HSU.
# Wake Up Preamble (16x 0x55)
WAKEUP_PREAMBLE = b'\x55' * 16

# Comando Padrão de Inicialização/Acordar (Get Firmware Version)
# Este é um comando completo que força o módulo a responder:
COMMAND_GET_FIRMWARE = b'\x55\x55\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\xFF\x03\xFD\xD4\x02\x2A\x00'

# Comando mais simples de Wake Up (0x55 x 16 bytes)
WAKEUP_COMMAND = b'\x55\x55\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00'


def testar_pn532():
    print(f"--- Teste de Comunicação PN532 (UART) ---")
    print(f"Porta: {PORTA_SERIAL} | Baud Rate: {BAUD_RATE}")

    try:
        # Inicializa a comunicação serial
        ser = serial.Serial(
            port=PORTA_SERIAL,
            baudrate=BAUD_RATE,
            timeout=TIMEOUT_LEITURA
        )
        time.sleep(0.5) # Pequena pausa para a porta abrir

        # 1. Limpa o buffer de entrada (caso haja lixo)
        ser.reset_input_buffer()
        print("Buffer serial limpo. Enviando comando de Wake Up...")
        
        # 2. Envia a sequência de Wake Up (acordar)
        ser.write(WAKEUP_COMMAND)
        time.sleep(0.1) 

        # 3. Envia um comando que requer resposta (Get Firmware Version)
        ser.write(COMMAND_GET_FIRMWARE)
        print(f"Comando de Fimware enviado: {COMMAND_GET_FIRMWARE.hex()}")

        # 4. Lê a resposta
        response = ser.read(30) # Tenta ler até 30 bytes de resposta

        ser.close()

        # 5. Analisa a resposta
        if response:
            print("\n-------------------------------------------")
            print("Resposta recebida do PN532!")
            print(f"RAW (Hex): {response.hex()}")

            # A resposta de firmware bem-sucedida deve conter "D5 03"
            if b'\xD5\x03' in response:
                print("\n✅ SUCESSO! Módulo PN532 está vivo e respondendo.")
                print("Versão do Firmware Detectada.")
            else:
                print("\n⚠️ ALERTA: Resposta recebida, mas não é a resposta de Firmware esperada.")
                print("Isso pode indicar um problema de comunicação (ruído/timing) ou fiação.")
                
        else:
            print("\n❌ FALHA: Nenhuma resposta recebida do PN532.")
            print("Verifique a fiação RX/TX e as configurações da porta COM.")

    except SerialException as e:
        print(f"\n❌ ERRO FATAL ao abrir a porta serial:")
        print(f"Garanta que a porta '{PORTA_SERIAL}' está correta e que o PuTTY está FECHADO.")
        print(f"Erro: {e}")
    except Exception as e:
        print(f"\n❌ Ocorreu um erro: {e}")


if __name__ == "__main__":
    testar_pn532()