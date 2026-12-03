# ClinSense — AF34 IoT & Big Data

**Caminho escolhido:** B — LocalStack + Docker Compose  
**Personalização proposta:** São Bernardo do Campo × FitClub × P527  
**Status:** protótipo inicial; execute e valide antes de declarar como concluído.

## Objetivo
Simular dez pulseiras MQTT com telemetria de BPM e SpO2. O paciente P527 passa a enviar valores anômalos após 120 segundos. O processador grava o histórico JSON no MinIO, registra leituras e alertas no DynamoDB local e tenta publicar alertas no SNS LocalStack.

## Pré-requisitos
Docker Desktop/Engine com Compose, Git e Python 3.10+ (para executar o simulador no host).

## Execução
1. `cp .env.example .env` (ou execute `./scripts/up.sh`, que cria `.env` com senhas aleatórias).
2. `chmod +x scripts/*.sh`
3. `./scripts/up.sh`
4. Em outro terminal: `python -m venv .venv`
5. Ative o ambiente virtual e execute `pip install -r requirements.txt`
6. Execute `python app/simulator.py` e aguarde pelo menos 2 minutos para a anomalia de P527.
7. Consulte os logs: `docker compose logs -f app`
8. MinIO Console: http://127.0.0.1:9001 (credenciais no `.env`).

## Consultas e evidências
- Mensagens MQTT: `docker compose exec mosquitto mosquitto_sub -t 'clinsense/#' -v`
- Logs do detector: `docker compose logs -f app`
- Objetos frios: MinIO Console, bucket `clinsense-raw`.
- Tabelas quentes/alertas: LocalStack DynamoDB (endpoint `http://localhost:4566`).
- Alerta: log do processador; publicação SNS local é tentada, mas precisa ser validada.

## Limitações conhecidas
Este protótipo usa um consumidor Python MQTT diretamente para MinIO e DynamoDB. **Ainda não implementa a topologia completa exigida na rubrica**: Firehose como buffer gerenciado, duas regras/ramificações independentes provisionadas por Terraform, Lambda implantada como função separada, TTL efetivamente habilitado nas tabelas, nem DuckDB configurado para consultar MinIO. Não declare esses itens como concluídos sem implementá-los e demonstrá-los. O SNS é criado e recebe publicação, mas não há assinatura de e-mail configurada.

## Segurança e dados
Somente identificadores sintéticos P520–P529; não use CPF, nome ou endereço de pacientes. Portas locais estão vinculadas a `127.0.0.1`. Segredos ficam no `.env`, ignorado pelo Git. Não publique `.env`, certificados ou estados Terraform.

## Log imutável para replay
O MinIO/object store conserva os arquivos JSON brutos e pode servir como fonte para reprocessamento histórico caso o detector mude. O DynamoDB Streams, isoladamente, não substitui esse histórico: sua retenção é limitada (24 horas). Para auditoria e replay de meses, mantenha o objeto bruto particionado e protegido contra alteração/exclusão.

## Uso de IA e autoria
Este projeto teve apoio do ChatGPT (GPT-6) para estruturar documentação, rascunhar código Python, Docker Compose e textos explicativos. O estudante deve revisar, executar, compreender e corrigir os arquivos antes da entrega. Trechos não executados ou não validados não devem ser apresentados como evidência de funcionamento.
