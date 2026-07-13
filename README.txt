COFRE — GERADOR DE SENHAS SEGURAS
===================================

Este projeto tem duas versões, cada uma na sua própria pasta:

web/
----
  index.html
  -> Abra este arquivo com duplo clique. Roda direto no navegador,
     sem precisar instalar nada. Nada é enviado para servidor algum:
     a senha é gerada e fica só na sua máquina (crypto.getRandomValues).

python/
-------
  gerador_senhas.py       -> versão de terminal / linha de comando
  gerador_senhas_gui.py   -> versão com interface gráfica (Tkinter)

  Instalação:
    pip install pyperclip

  Como usar:
    python gerador_senhas.py                 (modo interativo)
    python gerador_senhas.py --tamanho 20 --quantidade 5   (linha de comando)
    python gerador_senhas_gui.py             (interface gráfica)

  Use "python gerador_senhas.py --help" para ver todas as opções.


RECURSOS (nas três versões)
----------------------------
- Senha aleatória configurável (maiúsculas, minúsculas, números, símbolos)
- Garante pelo menos um caractere de cada tipo selecionado
- Remoção opcional de caracteres ambíguos (l, 1, I, O, 0)
- Modo passphrase (ex: cavalo-nuvem-jardim-42)
- Medidor de força da senha (entropia em bits)
- Geração de várias senhas de uma vez (lote)
- Cópia para a área de transferência com um clique
- Salvar/baixar as senhas geradas em .txt
