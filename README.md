# BTC Loteria

Minerador experimental de Bitcoin para o Terminal do macOS, testado em Apple Silicon. Usa apenas CPU e busca manter o uso médio próximo de 25% da capacidade lógica total. Não há limite rígido. A chance de encontrar um bloco com CPU é extremamente baixa.

## Como rodar

Requer Python 3.9+, zsh e ferramentas de linha de comando do Xcode (clang). Na pasta do projeto, execute o teste offline de cinco segundos antes de iniciar a mineração.

```sh
./minerar --teste
```

Para habilitar a temperatura, compile o leitor opcional. Ele usa APIs privadas do IOKit e pode não funcionar em todos os Macs. O painel mostra a maior leitura atual dos sensores PMU tdie.

```sh
clang temperatura.c -framework IOKit -framework CoreFoundation -o temperatura
```

Crie um arquivo local chamado `endereco.txt` com uma única linha contendo seu endereço público Bitcoin mainnet. Confira o endereço na carteira. O programa só verifica o formato. Nunca use a chave privada ou a frase de recuperação.

```sh
./minerar
```

Também é possível passar o endereço público como argumento. Para usar o atalho, adicione `alias lottery='~/btc-loteria/minerar'` ao arquivo `~/.zshrc`, ajustando o caminho se necessário.

## Operação

- A primeira execução abre o painel e inicia o trabalho. Outra execução na mesma pasta abre apenas o painel. Ctrl+C na janela principal encerra a mineração.
- O painel atualiza a cada dois segundos. A melhor dificuldade é o recorde da sessão, sem garantia de pagamento.
- O programa envia o endereço público ao [Solo CKPool](https://solo.ckpool.org/) por Stratum TCP sem TLS na porta 3333. Consulte as condições e taxas do serviço.
- Um bloco candidato gera um aviso e uma entrada em `candidatos.log`. Verifique o hash na blockchain para confirmar a inclusão. Uma share aceita não confirma um bloco.

## Código

- `minerar` compila a biblioteca de mineração e inicia o Python.
- `miner.py` gerencia Stratum, trabalhos, controle de CPU e painel.
- `scan.c` testa nonces com SHA-256 duplo via CommonCrypto.
- `temperatura.c` consulta os sensores do Mac.

O Git inclui somente os arquivos listados em `.gitignore`. Adicione uma exceção para cada novo arquivo de código que quiser versionar.
