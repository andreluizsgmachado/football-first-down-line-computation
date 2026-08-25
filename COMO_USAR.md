# 🏈 Aplicação Linha Amarela da NFL - Guia de Uso

## ✅ Funcionou!

O vídeo foi gerado com sucesso: **`nfl_yellow_line_output.mp4`** (4.4 MB)

---

## 📋 Como Executar

### Opção 1: Versão Servidor (Recomendada para servidores sem interface gráfica)

```bash
cd /workspace
python nfl_server.py
```

Esta versão:
- ✅ Não precisa de interface gráfica
- ✅ Gera um arquivo de vídeo automaticamente
- ✅ Personalizável via parâmetros

### Opção 2: Versão Interativa (Precisa de display/X11)

```bash
cd /workspace
python nfl_simple.py
```

Esta versão:
- 🖱️ Permite clicar no vídeo para posicionar as linhas
- ⚠️ Precisa de ambiente gráfico (não funciona em servidor headless)

---

## 🎛️ Personalização

### Na versão servidor (`nfl_server.py`):

Edite os parâmetros no final do arquivo:

```python
app = NFLLineServer(
    video_path, 
    first_down_x_ratio=0.4,   # Primeira linha (amarela) - 40% da esquerda
    scrimmage_x_ratio=0.6     # Segunda linha (marrom) - 60% da esquerda
)
```

**Valores:**
- `first_down_x_ratio`: Posição horizontal da linha de first down (0.0 a 1.0)
- `scrimmage_x_ratio`: Posição horizontal da linha de scrimmage (0.0 a 1.0)

### Exemplos:

```python
# Linhas próximas do centro
first_down_x_ratio=0.45
scrimmage_x_ratio=0.55

# Linhas mais separadas
first_down_x_ratio=0.3
scrimmage_x_ratio=0.7

# Para simular diferentes distâncias de first down
# (cada 10 yards = ~5% da tela em visão típica)
first_down_x_ratio=0.40   # Linha atual
scrimmage_x_ratio=0.45    # First down a 5 yards
```

---

## 📁 Arquivos Criados

| Arquivo | Descrição |
|---------|-----------|
| `nfl_server.py` | Versão para servidor (sem GUI) |
| `nfl_simple.py` | Versão interativa (com mouse) |
| `nfl_yellow_line_output.mp4` | Vídeo de saída gerado |
| `nfl_yellow_line_app.py` | Versão original completa |

---

## 🔧 Parâmetros Técnicos

### Detecção do Campo (HSV)

Os valores padrão para detectar o campo verde:

```python
hsv_low = np.array([35, 40, 40])    # Verde mínimo
hsv_high = np.array([85, 255, 255]) # Verde máximo
```

Para ajustar, edite no código conforme a tonalidade do campo no seu vídeo.

### Espessura da Linha

A espessura é calculada automaticamente baseada na altura do vídeo:

```python
thickness = max(3, int(height / 120))
```

---

## 🚀 Uso Avançado

### Processar vídeo inteiro sem limite:

```python
output_file = app.process_video(
    output_path='meu_video_com_linha.mp4',
    max_frames=None  # Processa tudo
)
```

### Usar seu próprio vídeo:

```python
app = NFLLineServer(
    'caminho/para/seu_video.mp4',
    first_down_x_ratio=0.4,
    scrimmage_x_ratio=0.6
)
```

---

## 🎯 Como Funciona

1. **Detecção do Campo**: Usa cores HSV para identificar apenas o gramado verde
2. **Homografia**: Transforma perspectiva para simular visão de cima
3. **Linhas Verticais**: Desenha linhas no espaço transformado
4. **Transformação Inversa**: Traz as linhas de volta para a perspectiva original
5. **Máscara**: Aplica linhas apenas no campo (jogadores ficam por cima)

---

## 📊 Resultado

O vídeo gerado mostra:
- 🟡 **Linha Amarela**: First Down (onde o time precisa chegar)
- 🟤 **Linha Marrom**: Scrimmage (posição atual da bola)
- ✨ **Efeito Realista**: Jogadores aparecem sobre as linhas

---

## ❓ Problemas Comuns

### "Não foi possível ler o vídeo"
- Verifique se o arquivo de vídeo existe
- Teste com outro formato (MP4, AVI, MOV)

### "moov atom not found"
- O vídeo pode estar corrompido ou incompleto
- Tente rebaixar/regravar o vídeo

### Linhas não aparecem corretamente
- Ajuste `first_down_x_ratio` e `scrimmage_x_ratio`
- Verifique se o campo é verde (ajuste HSV se necessário)

---

## 📞 Precisa de Ajuda?

Para personalizações avançadas:
- Múltiplas câmeras
- Detecção automática da posição da bola
- Integração com dados reais da NFL

Entre em contato para desenvolvimento customizado!
