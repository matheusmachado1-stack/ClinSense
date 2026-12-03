# ADR-001 — Escolha do Caminho B e pipeline inicial

## Contexto
A ClinSense precisa receber telemetria de dez pulseiras simuladas, detectar leituras críticas em menos de 30 segundos e conservar histórico bruto para auditoria e reprocessamento. O prazo e a disponibilidade de cartão tornam relevante evitar cobrança cloud real.

## Decisão
Escolhemos o Caminho B (LocalStack + Docker Compose), sujeito à confirmação de que o professor aceita a realização individual. O protótipo usa Mosquitto para MQTT, MinIO como object store e LocalStack para simular APIs AWS de DynamoDB e SNS. Um consumidor Python processa as mensagens e grava histórico JSON e dados quentes.

A versão atual não implementa Firehose como buffer nem Lambda separada; portanto, é uma fundação demonstrável, não uma implementação integral da rubrica.

## Consequências
- **Custo/risco:** execução local evita consumo de serviços AWS pagos; há custo de máquina/energia, mas não cobrança por uso cloud.
- **Free Tier:** Kinesis Data Streams e Timestream não devem ser presumidos como gratuitos; evitar esses serviços reduz risco financeiro.
- **Lock-in:** a descontinuação do GCP IoT Core em 2023 ilustra risco de dependência de serviço gerenciado. MQTT e arquivos JSON em object storage reduzem acoplamento.
- **Limitações:** LocalStack Community não garante paridade total com AWS; Firehose/Lambda/TTL/analytics precisam ser verificados e completados. A arquitetura proposta atende como protótipo local e precisa de validação antes de ser considerada equivalente ao caminho completo.

## Alternativa considerada
Kafka/MSK forneceria retenção e replay mais explícitos, mas elevaria a complexidade operacional e o custo. Um buffer gerenciado como Firehose simplificaria entrega ao object store, mas sua integração precisa ser implementada para cumprir integralmente o enunciado.
