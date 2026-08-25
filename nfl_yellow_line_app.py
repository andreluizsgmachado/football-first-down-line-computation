"""
Aplicação Interativa para Desenhar Linha Amarela do First Down da NFL

Esta aplicação permite carregar um vídeo de futebol americano e desenhar
em tempo real a linha amarela do first down e a linha de scrimmage.

Como usar:
1. Execute: python nfl_yellow_line_app.py
2. Selecione um vídeo ou use o vídeo de teste
3. Clique na linha de first down (amarela)
4. Clique na linha de scrimmage (marrom)
5. Ajuste os valores HSV se necessário
6. Veja o vídeo com as linhas desenhadas

Autor: Baseado no projeto football-first-down-line-computation
"""

import cv2
import numpy as np
import sys
from pathlib import Path


class LinePicker:
    """Classe para selecionar pontos de linha no vídeo"""
    
    def __init__(self, frame, title="Selecione os pontos"):
        self._frame = frame
        self.refPt = list()
        self.first_down_point = list()
        self.scrimmage_point = list()
        
        cv2.imshow(title, self._frame)
        cv2.setMouseCallback(title, self.click_gather_point)
        
        print("\n" + "="*60)
        print("INSTRUÇÕES:")
        print("="*60)
        print("1. Clique na LINHA DE FIRST DOWN (onde o time precisa chegar)")
        print("2. Clique na LINHA DE SCRIMMAGE (posição atual da bola)")
        print("3. Pressione qualquer tecla para continuar")
        print("="*60)
        
        cv2.waitKey(0)
        cv2.destroyAllWindows()
        
        if len(self.refPt) >= 1:
            self.first_down_point = self.refPt[0]
        if len(self.refPt) >= 2:
            self.scrimmage_point = self.refPt[1]
            
    def click_gather_point(self, event, x, y, flags, param):
        if event == cv2.EVENT_LBUTTONDOWN:
            point = (x, y)
            self.refPt.append(point)
            print(f"Ponto {len(self.refPt)}: {point}")
            
            # Desenha círculo no ponto selecionado
            frame_copy = self._frame.copy()
            for i, pt in enumerate(self.refPt):
                color = (0, 255, 255) if i == 0 else (0, 0, 255)
                label = "First Down" if i == 0 else "Scrimmage"
                cv2.circle(frame_copy, pt, 10, color, -1)
                cv2.putText(frame_copy, label, (pt[0]+15, pt[1]), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
            cv2.imshow("Selecione os pontos", frame_copy)


class HSVTrackbar:
    """Classe para ajustar valores HSV da máscara do campo"""
    
    def __init__(self, frame):
        self.frame = frame
        self.hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        
        # Valores padrão para campo de futebol
        self.low_green = np.array([35, 40, 40])
        self.high_green = np.array([85, 255, 255])
        
        self.setup_trackbars()
        
    def setup_trackbars(self):
        cv2.namedWindow('Ajuste HSV - Campo Verde')
        
        # Trackbars para HSV Low
        cv2.createTrackbar('H Min', 'Ajuste HSV - Campo Verde', 35, 179, self.nothing)
        cv2.createTrackbar('S Min', 'Ajuste HSV - Campo Verde', 40, 255, self.nothing)
        cv2.createTrackbar('V Min', 'Ajuste HSV - Campo Verde', 40, 255, self.nothing)
        
        # Trackbars para HSV High
        cv2.createTrackbar('H Max', 'Ajuste HSV - Campo Verde', 85, 179, self.nothing)
        cv2.createTrackbar('S Max', 'Ajuste HSV - Campo Verde', 255, 255, self.nothing)
        cv2.createTrackbar('V Max', 'Ajuste HSV - Campo Verde', 255, 255, self.nothing)
        
    def nothing(self, x):
        pass
        
    def get_mask(self):
        while True:
            # Get trackbar positions
            h_min = cv2.getTrackbarPos('H Min', 'Ajuste HSV - Campo Verde')
            s_min = cv2.getTrackbarPos('S Min', 'Ajuste HSV - Campo Verde')
            v_min = cv2.getTrackbarPos('V Min', 'Ajuste HSV - Campo Verde')
            h_max = cv2.getTrackbarPos('H Max', 'Ajuste HSV - Campo Verde')
            s_max = cv2.getTrackbarPos('S Max', 'Ajuste HSV - Campo Verde')
            v_max = cv2.getTrackbarPos('V Max', 'Ajuste HSV - Campo Verde')
            
            low = np.array([h_min, s_min, v_min])
            high = np.array([h_max, s_max, v_max])
            
            mask = cv2.inRange(self.hsv, low, high)
            result = cv2.bitwise_and(self.frame, self.frame, mask=mask)
            
            # Display
            cv2.imshow('Original', self.frame)
            cv2.imshow('Mascara', mask)
            cv2.imshow('Resultado', result)
            
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                break
            elif key == ord('s'):
                cv2.destroyAllWindows()
                return low, high
                
        cv2.destroyAllWindows()
        return low, high


class ModelTransformer:
    """Transforma entre o frame do vídeo e o modelo do campo"""
    
    def __init__(self, frame_shape, model_image_path=None):
        self.rows, self.cols = frame_shape[:2]
        
        # Se não tiver imagem do modelo, cria um modelo simples
        if model_image_path and Path(model_image_path).exists():
            self.model = cv2.imread(model_image_path)
            self.model = cv2.resize(self.model, (self.cols, self.rows))
        else:
            # Cria um modelo básico de campo
            self.model = self.create_simple_field_model()
            
        self.params = {'upperLineY': int(self.rows * 0.15), 
                      'lowerLineY': int(self.rows * 0.85)}
                      
        self.H = np.identity(3, np.float32)
        
    def create_simple_field_model(self):
        """Cria um modelo simples de campo de futebol"""
        model = np.zeros((1080, 1920, 3), dtype=np.uint8)
        model[:] = [34, 139, 34]  # Verde campo
        
        # Linhas brancas
        for i in range(0, 1920, 160):
            cv2.line(model, (i, 100), (i, 980), (255, 255, 255), 3)
            
        cv2.line(model, (0, 100), (1920, 100), (255, 255, 255), 3)
        cv2.line(model, (0, 980), (1920, 980), (255, 255, 255), 3)
        
        return model
        
    def set_homography_from_points(self, frame_points, model_points):
        """Calcula homografia a partir de pontos correspondentes"""
        frame_pts = np.float32(frame_points)
        model_pts = np.float32(model_points)
        self.H = cv2.getPerspectiveTransform(frame_pts, model_pts)
        
    def set_default_homography(self):
        """Define homografia padrão para ângulo comum de transmissão"""
        # Pontos padrão para câmera de transmissão lateral
        frame_points = [
            (int(self.cols * 0.1), int(self.rows * 0.4)),
            (int(self.cols * 0.9), int(self.rows * 0.4)),
            (int(self.cols * 0.1), int(self.rows * 0.8)),
            (int(self.cols * 0.9), int(self.rows * 0.8))
        ]
        
        model_points = [
            (int(self.cols * 0.1), int(self.rows * 0.15)),
            (int(self.cols * 0.9), int(self.rows * 0.15)),
            (int(self.cols * 0.1), int(self.rows * 0.85)),
            (int(self.cols * 0.9), int(self.rows * 0.85))
        ]
        
        self.set_homography_from_points(frame_points, model_points)


class LineDrawer:
    """Desenha as linhas no vídeo"""
    
    def __init__(self, model_transformer, first_down_point, scrimmage_point, hsv_range):
        self.modelTr = model_transformer
        self.hsv_low, self.hsv_high = hsv_range
        
        # Converte pontos para o modelo
        if first_down_point:
            homo_point = np.array([[first_down_point]], dtype=np.float32)
            self.point_in_model = cv2.perspectiveTransform(homo_point, self.modelTr.H)
        else:
            self.point_in_model = None
            
        if scrimmage_point:
            homo_scrimmage = np.array([[scrimmage_point]], dtype=np.float32)
            self.scrimmage_in_model = cv2.perspectiveTransform(homo_scrimmage, self.modelTr.H)
        else:
            self.scrimmage_in_model = None
            
    def draw_lines(self, frame):
        """Desenha as linhas no frame"""
        if self.point_in_model is None or self.scrimmage_in_model is None:
            return frame
            
        height, width = frame.shape[:2]
        
        # Calcula pontos das linhas no frame
        inv_H = cv2.invert(self.modelTr.H)[1]
        
        # Primeira linha (First Down - Amarela)
        x_fd = int(self.point_in_model[0][0][0])
        model_fd_start = (x_fd, self.modelTr.params['upperLineY'])
        model_fd_end = (x_fd, self.modelTr.params['lowerLineY'])
        
        model_pts_fd = np.array([model_fd_start, model_fd_end], dtype=np.float32)
        field_pts_fd = cv2.perspectiveTransform(np.array([model_pts_fd]), inv_H)
        
        fd_start = tuple(field_pts_fd[0][0].astype(int))
        fd_end = tuple(field_pts_fd[0][1].astype(int))
        
        # Segunda linha (Scrimmage - Marrom/Laranja)
        x_scr = int(self.scrimmage_in_model[0][0][0])
        model_scr_start = (x_scr, self.modelTr.params['upperLineY'])
        model_scr_end = (x_scr, self.modelTr.params['lowerLineY'])
        
        model_pts_scr = np.array([model_scr_start, model_scr_end], dtype=np.float32)
        field_pts_scr = cv2.perspectiveTransform(np.array([model_pts_scr]), inv_H)
        
        scr_start = tuple(field_pts_scr[0][0].astype(int))
        scr_end = tuple(field_pts_scr[0][1].astype(int))
        
        # Cria máscara do campo
        hsv_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        field_mask = cv2.inRange(hsv_frame, self.hsv_low, self.hsv_high)
        
        # Dilata máscara para cobrir melhor o campo
        kernel = np.ones((5, 5), np.uint8)
        field_mask = cv2.dilate(field_mask, kernel, iterations=2)
        field_mask = cv2.erode(field_mask, kernel, iterations=1)
        
        # Cria imagem das linhas
        line_img = np.zeros_like(frame)
        scrimmage_img = np.zeros_like(frame)
        
        # Desenha linha amarela (First Down)
        thickness = max(3, int(height / 120))
        cv2.line(line_img, fd_start, fd_end, (0, 200, 255), thickness)
        
        # Desenha linha de scrimmage (laranja/marrom)
        cv2.line(scrimmage_img, scr_start, scr_end, (20, 100, 200), thickness)
        
        # Aplica máscara para as linhas aparecerem apenas no campo
        line_mask = cv2.inRange(line_img, (0, 200, 255), (0, 200, 255))
        scrimmage_mask = cv2.inRange(scrimmage_img, (20, 100, 200), (20, 100, 200))
        
        # Combina máscaras com o campo
        combined_mask = cv2.bitwise_or(line_mask, scrimmage_mask)
        field_only = cv2.bitwise_and(combined_mask, field_mask)
        
        # Aplica as linhas ao frame original
        result = frame.copy()
        result[field_only > 0] = cv2.addWeighted(line_img, 0.7, scrimmage_img, 0.7, 0)[field_only > 0]
        
        # Adiciona texto informativo
        cv2.putText(result, "FIRST DOWN", (fd_start[0]-50, fd_start[1]-10),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 200, 255), 2)
        cv2.putText(result, "SCRIMMAGE", (scr_start[0]-50, scr_start[1]-10),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (20, 100, 200), 2)
        
        return result


def main():
    print("="*60)
    print("APLICATIVO DA LINHA AMARELA DO FIRST DOWN - NFL")
    print("="*60)
    
    # Seleciona vídeo
    print("\nOpções de vídeo:")
    print("1. Usar vídeo de teste (test_footage.mp4)")
    print("2. Selecionar arquivo de vídeo")
    print("3. Usar webcam")
    
    choice = input("\nEscolha uma opção (1-3): ").strip()
    
    cap = None
    video_path = None
    
    if choice == '1':
        video_path = 'test_footage.mp4'
        if not Path(video_path).exists():
            print(f"Vídeo de teste não encontrado: {video_path}")
            print("Por favor, escolha outra opção.")
            return
        cap = cv2.VideoCapture(video_path)
        
    elif choice == '2':
        from tkinter import Tk, filedialog
        root = Tk()
        root.withdraw()
        video_path = filedialog.askopenfilename(
            title="Selecione um vídeo",
            filetypes=[("Video files", "*.mp4 *.avi *.mov *.mkv"), ("All files", "*.*")]
        )
        root.destroy()
        
        if not video_path:
            print("Nenhum vídeo selecionado.")
            return
        cap = cv2.VideoCapture(video_path)
        
    elif choice == '3':
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            print("Não foi possível acessar a webcam.")
            return
    else:
        print("Opção inválida.")
        return
    
    # Lê primeiro frame
    ret, frame = cap.read()
    if not ret:
        print("Não foi possível ler o vídeo.")
        return
    
    print(f"\nResolução do vídeo: {frame.shape[1]}x{frame.shape[0]}")
    
    # Cria transformador do modelo
    model_tr = ModelTransformer(frame.shape)
    model_tr.set_default_homography()
    
    # Seleciona pontos das linhas
    print("\n--- SELEÇÃO DE PONTOS ---")
    lp = LinePicker(frame.copy())
    
    if not lp.first_down_point:
        print("Erro: Primeiro ponto (first down) não selecionado.")
        return
        
    print(f"\nFirst Down: {lp.first_down_point}")
    if lp.scrimmage_point:
        print(f"Scrimmage: {lp.scrimmage_point}")
    else:
        print("Scrimmage não selecionado, usando same position as first down")
        lp.scrimmage_point = lp.first_down_point
    
    # Ajuste HSV opcional
    print("\n--- AJUSTE HSV (OPCIONAL) ---")
    print("Deseja ajustar os valores HSV para detectar o campo?")
    print("Pressione 's' para salvar os valores ou 'q' para pular")
    
    hsv_picker = HSVTrackbar(frame.copy())
    hsv_low, hsv_high = hsv_picker.get_mask()
    
    print(f"\nValores HSV selecionados:")
    print(f"Low:  {hsv_low}")
    print(f"High: {hsv_high}")
    
    # Cria desenhista de linhas
    drawer = LineDrawer(model_tr, lp.first_down_point, lp.scrimmage_point, (hsv_low, hsv_high))
    
    # Processa vídeo
    print("\n--- PROCESSANDO VÍDEO ---")
    print("Pressione 'q' para sair, 'p' para pausar")
    
    frame_count = 0
    
    while True:
        ret, frame = cap.read()
        if not ret:
            if video_path:
                # Reinicia vídeo
                cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                ret, frame = cap.read()
                if not ret:
                    break
            else:
                break
        
        # Desenha linhas
        result = drawer.draw_lines(frame)
        
        # Mostra informações
        fps = cap.get(cv2.CAP_PROP_FPS)
        if fps > 0:
            cv2.putText(result, f"FPS: {fps:.1f}", (10, 30),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        
        cv2.putText(result, f"Frame: {frame_count}", (10, 60),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        
        # Mostra resultado
        cv2.imshow('NFL Yellow Line - First Down', result)
        
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break
        elif key == ord('p'):
            print("Vídeo pausado. Pressione qualquer tecla para continuar.")
            cv2.waitKey(0)
        
        frame_count += 1
    
    # Limpeza
    cap.release()
    cv2.destroyAllWindows()
    print("\nAplicação finalizada!")


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nAplicação interrompida pelo usuário.")
    except Exception as e:
        print(f"\nErro: {e}")
        import traceback
        traceback.print_exc()
