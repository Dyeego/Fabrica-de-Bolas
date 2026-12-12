# Fábrica de Bolas: controle de estoque

Sistema de estoque no terminal, feito em Python com SQLite, para uma fábrica de bolas. Controla os insumos, as receitas dos produtos e o estoque de produtos acabados.

## O que ele faz

- Cadastra insumos e controla entradas e saídas
- Cadastra produtos com receita (quanto de cada insumo cada unidade usa)
- Fabrica produtos: confere se há insumo suficiente, desconta do estoque e soma nos produtos acabados
- Mostra o estoque de insumos e de produtos acabados

## Como rodar

É preciso ter o Python 3 instalado. No terminal, dentro da pasta do projeto:

    py estoque.py

O banco de dados (estoque.db) é criado automaticamente na primeira execução.

## Menu

1. Cadastrar insumo
2. Listar insumos
3. Registrar entrada de insumo
4. Registrar saída de insumo
5. Cadastrar produto
6. Listar produtos
7. Fabricar produto
8. Ver estoque de produtos acabados
0. Sair

## Como usar pela primeira vez

1. Cadastre os insumos (opção 1)
2. Cadastre um produto com a receita (opção 5)
3. Fabrique unidades (opção 7)
4. Confira o estoque de acabados (opção 8)

## Tecnologias

Python 3 e SQLite (biblioteca sqlite3, que já vem com o Python).