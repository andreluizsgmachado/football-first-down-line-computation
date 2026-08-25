# 🏈 Aplicação da Linha Amarela do First Down - NFL

Aplicação interativa em Python que desenha em tempo real a linha amarela do **first down** e a linha de **scrimmage** em vídeos de futebol americano, similar ao sistema usado pela NFL nas transmissões de TV.

![NFL Yellow Line](https://platform.vox.com/wp-content/uploads/sites/2/chorus/uploads/chorus_asset/file/6003535/yellowline.0.gif?quality=90&strip=all&crop=0,0,100,100)

## 📋 Funcionalidades

- ✅ Carregar vídeos de futebol americano (MP4, AVI, MOV, MKV)
- ✅ Seleção interativa dos pontos de first down e scrimmage
- ✅ Ajuste fino da detecção do campo usando valores HSV
- ✅ Desenho em tempo real das linhas no vídeo
- ✅ Suporte para webcam (opcional)
- ✅ Máscaras inteligentes para as linhas aparecerem apenas no campo
- ✅ Efeito de sobreposição realista (jogadores ficam na frente da linha)

## 🔧 Requisitos

- Python 3.5+
- OpenCV 5.0+
- NumPy

### Instalação das Dependências

```bash
pip install opencv-python numpy
```

## 🚀 Como Usar

### Passo 1: Execute a Aplicação

```bash
python nfl_yellow_line_app.py
```

### Passo 2: Selecione o Vídeo

Você terá 3 opções:
1. **Usar vídeo de teste** - Usa o vídeo `test_footage.mp4` incluso
2. **Selecionar arquivo** - Escolhe um vídeo do seu computador
3. **Usar webcam** - Captura ao vivo da webcam

### Passo 3: Marque os Pontos das Linhas

Uma janela abrirá com o primeiro frame do vídeo:

1. **Clique na LINHA DE FIRST DOWN** (onde o time precisa chegar para ganhar novas descidas)
   - Aparecerá um círculo amarelo
   
2. **Clique na LINHA DE SCRIMMAGE** (posição atual da bola)
   - Aparecerá um círculo vermelho

3. Pressione qualquer tecla para continuar

### Passo 4: Ajuste HSV (Opcional)

Para garantir que as linhas apareçam apenas no campo verde:

- Use os sliders para ajustar os valores HSV
- Observe a máscara gerada em tempo real
- Pressione **'s'** para salvar os valores
- Pressione **'q'** para pular e usar valores padrão

**Valores HSV recomendados para campo verde:**
- H (Hue): 35-85
- S (Saturation): 40-255
- V (Value): 40-255

### Passo 5: Assista o Vídeo com as Linhas

O vídeo será reproduzido com:
- 🟡 **Linha Amarela** - First Down
- 🟤 **Linha Marrom/Laranja** - Scrimmage

**Controles durante a reprodução:**
- **'q'** - Sair
- **'p'** - Pausar/Continuar

## 🎯 Como Funciona

### 1. Homografia (Transformação Perspectiva)

A aplicação usa uma matriz de homografia para mapear o vídeo para um modelo de campo de futebol visto de cima. Isso permite calcular onde as linhas devem aparecer considerando o ângulo da câmera.

```
Vídeo Original → Homografia → Modelo do Campo → Linha Vertical → Homografia Inversa → Vídeo com Linha
```

### 2. Detecção do Campo (HSV)

O espaço de cor HSV é usado para detectar apenas o gramado verde:
- **H (Hue)**: Tonalidade do verde
- **S (Saturation)**: Intensidade da cor
- **V (Value)**: Brilho

Isso garante que as linhas só apareçam no campo, não nos jogadores ou arquibancadas.

### 3. Desenho das Linhas

As linhas são desenhadas:
1. No modelo do campo (vistas de cima)
2. Transformadas de volta para a perspectiva do vídeo
3. Aplicadas com máscara para respeitar jogadores e objetos

## 📁 Estrutura do Projeto

```
/workspace/
├── nfl_yellow_line_app.py    # Aplicação principal
├── test_footage.mp4          # Vídeo de exemplo
├── README_NFL_LINE.md        # Este arquivo
├── main.py                   # Código original de referência
├── LineDrawer.py             # Módulo de desenho de linhas
├── ModelTransformer.py       # Transformação de homografia
├── LinePicker.py             # Seleção de pontos
└── HSVTrackbar.py            # Ajuste de cores HSV
```

## 🎨 Personalização

### Cores das Linhas

No código `nfl_yellow_line_app.py`, você pode modificar:

```python
# Linha do First Down (Amarela)
cv2.line(line_img, fd_start, fd_end, (0, 200, 255), thickness)
# Formato BGR: (Blue, Green, Red) = (0, 200, 255) = Amarelo

# Linha de Scrimmage (Marrom/Laranja)
cv2.line(scrimmage_img, scr_start, scr_end, (20, 100, 200), thickness)
# Formato BGR: (20, 100, 200) = Marrom/Laranja
```

### Espessura da Linha

```python
thickness = max(3, int(height / 120))
# Ajuste o divisor para linhas mais grossas (>120) ou finas (<120)
```

### Posição do Texto

```python
cv2.putText(result, "FIRST DOWN", (fd_start[0]-50, fd_start[1]-10), ...)
# Modifique as coordenadas para reposicionar o texto
```

## 🔍 Solução de Problemas

### As linhas não aparecem no campo

**Problema**: A detecção HSV não está capturando o verde do campo.

**Solução**: 
- Ajuste os valores HSV usando a ferramenta de trackbars
- Diminua o valor mínimo de S (Saturation) para campos menos vibrantes
- Aumente o valor máximo de V (Value) para campos muito iluminados

### As linhas aparecem nos jogadores

**Problema**: A máscara do campo não está excluindo jogadores corretamente.

**Solução**:
- Ajuste os valores HSV para serem mais restritivos
- O ideal é capturar apenas o verde do gramado

### As linhas estão tortas ou na posição errada

**Problema**: A homografia não está correta para o ângulo da câmera.

**Solução**:
- Para câmeras em ângulos diferentes, será necessário implementar seleção manual de 4 pontos de referência
- Ou ajustar os pontos padrão no método `set_default_homography()`

### O vídeo não carrega

**Problema**: Codec não suportado.

**Solução**:
- Converta o vídeo para MP4 com codec H.264
- Use ferramentas como FFmpeg: `ffmpeg -i input.avi -c:v libx264 output.mp4`

## 📚 Referências

Este projeto é baseado em:
- [football-first-down-line-computation](https://github.com/jmprovencher/football-first-down-line-computation) por Jean-Michel Provencher
- Artigo: [How ESPN's Virtual Yellow First-Down Line Works](https://www.vox.com/2016/2/6/10919538/nfl-yellow-first-down-line-espn)
- Sistema Sportvision 1st & Ten (pioneiro da tecnologia em 1998)

## 🎥 Exemplo de Uso

```python
# Uso programático (avançado)
import cv2
from nfl_yellow_line_app import ModelTransformer, LineDrawer, HSVTrackbar

cap = cv2.VideoCapture('meu_video.mp4')
ret, frame = cap.read()

# Configurar transformador
model_tr = ModelTransformer(frame.shape)
model_tr.set_default_homography()

# Selecionar pontos manualmente
first_down = (640, 360)  # (x, y)
scrimmage = (540, 360)   # (x, y)

# Configurar HSV
hsv_low = np.array([35, 40, 40])
hsv_high = np.array([85, 255, 255])

# Criar drawer
drawer = LineDrawer(model_tr, first_down, scrimmage, (hsv_low, hsv_high))

# Processar frames
while True:
    ret, frame = cap.read()
    if not ret:
        break
    
    result = drawer.draw_lines(frame)
    cv2.imshow('Resultado', result)
    
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
```

## 🤝 Contribuições

Sinta-se à vontade para melhorar a aplicação:
- Adicionar detecção automática de linhas do campo
- Implementar rastreamento de câmera em tempo real
- Suporte a múltiplos ângulos de câmera
- Exportar vídeo processado para arquivo

## 📄 Licença

Projeto educacional baseado em código open source. Use livremente para aprendizado e projetos pessoais.

---

**Divirta-se analisando jogadas de futebol americano como um profissional! 🏈**
