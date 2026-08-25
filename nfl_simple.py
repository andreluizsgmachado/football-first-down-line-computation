"""
Versão Simplificada - Linha Amarela NFL
Esta versão roda automaticamente sem necessidade de input do usuário
"""

import cv2
import numpy as np
from pathlib import Path


class SimpleNFLLineApp:
    """Aplicação simplificada para desenhar linha amarela da NFL"""
    
    def __init__(self, video_path):
        self.video_path = video_path
        self.cap = cv2.VideoCapture(video_path)
        
        # Lê primeiro frame para configuração
        ret, frame = self.cap.read()
        if not ret:
            raise Exception("Não foi possível ler o vídeo")
        
        self.frame_shape = frame.shape[:2]
        self.hsv_low = np.array([35, 40, 40])
        self.hsv_high = np.array([85, 255, 255])
        
        # Pontos padrão (ajuste conforme necessário)
        # Primeiro clique: First Down (amarelo)
        # Segundo clique: Scrimmage (marrom)
        self.first_down_point = None
        self.scrimmage_point = None
        
        # Configura homografia padrão
        self.setup_homography(frame.shape)
        
    def setup_homography(self, shape):
        """Configura homografia padrão para visão lateral"""
        rows, cols = shape[:2]
        
        # Pontos padrão para câmera de transmissão
        frame_points = [
            (int(cols * 0.1), int(rows * 0.4)),
            (int(cols * 0.9), int(rows * 0.4)),
            (int(cols * 0.1), int(rows * 0.8)),
            (int(cols * 0.9), int(rows * 0.8))
        ]
        
        model_points = [
            (int(cols * 0.1), int(rows * 0.15)),
            (int(cols * 0.9), int(rows * 0.15)),
            (int(cols * 0.1), int(rows * 0.85)),
            (int(cols * 0.9), int(rows * 0.85))
        ]
        
        self.H = cv2.getPerspectiveTransform(
            np.float32(frame_points), 
            np.float32(model_points)
        )
        
        self.params = {
            'upperLineY': int(rows * 0.15),
            'lowerLineY': int(rows * 0.85)
        }
    
    def click_callback(self, event, x, y, flags, param):
        """Callback para cliques do mouse"""
        if event == cv2.EVENT_LBUTTONDOWN:
            point = (x, y)
            if self.first_down_point is None:
                self.first_down_point = point
                print(f"✓ First Down selecionado: {point}")
            elif self.scrimmage_point is None:
                self.scrimmage_point = point
                print(f"✓ Scrimmage selecionado: {point}")
            else:
                # Reinicia
                self.first_down_point = point
                self.scrimmage_point = None
                print(f"↻ Reiniciando... First Down: {point}")
    
    def draw_lines(self, frame):
        """Desenha as linhas no frame"""
        if self.first_down_point is None:
            return frame
        
        # Usa scrimmage igual ao first down se não selecionado
        scr_point = self.scrimmage_point if self.scrimmage_point else self.first_down_point
        
        height, width = frame.shape[:2]
        inv_H = cv2.invert(self.H)[1]
        
        # Transforma pontos para o modelo
        fd_model = cv2.perspectiveTransform(
            np.array([[self.first_down_point]], dtype=np.float32), 
            self.H
        )[0][0]
        
        scr_model = cv2.perspectiveTransform(
            np.array([[scr_point]], dtype=np.float32), 
            self.H
        )[0][0]
        
        # Primeira linha (First Down - Amarela)
        x_fd = int(fd_model[0])
        model_fd_start = (x_fd, self.params['upperLineY'])
        model_fd_end = (x_fd, self.params['lowerLineY'])
        
        model_pts_fd = np.array([model_fd_start, model_fd_end], dtype=np.float32)
        field_pts_fd = cv2.perspectiveTransform(np.array([model_pts_fd]), inv_H)
        
        fd_start = tuple(field_pts_fd[0][0].astype(int))
        fd_end = tuple(field_pts_fd[0][1].astype(int))
        
        # Segunda linha (Scrimmage - Marrom/Laranja)
        x_scr = int(scr_model[0])
        model_scr_start = (x_scr, self.params['upperLineY'])
        model_scr_end = (x_scr, self.params['lowerLineY'])
        
        model_pts_scr = np.array([model_scr_start, model_scr_end], dtype=np.float32)
        field_pts_scr = cv2.perspectiveTransform(np.array([model_pts_scr]), inv_H)
        
        scr_start = tuple(field_pts_scr[0][0].astype(int))
        scr_end = tuple(field_pts_scr[0][1].astype(int))
        
        # Cria máscara do campo verde
        hsv_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        field_mask = cv2.inRange(hsv_frame, self.hsv_low, self.hsv_high)
        
        # Dilata máscara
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
        if self.scrimmage_point:
            cv2.line(scrimmage_img, scr_start, scr_end, (20, 100, 200), thickness)
        
        # Combina máscaras
        line_mask = cv2.inRange(line_img, (0, 200, 255), (0, 200, 255))
        scrimmage_mask = cv2.inRange(scrimmage_img, (20, 100, 200), (20, 100, 200))
        
        combined_mask = cv2.bitwise_or(line_mask, scrimmage_mask)
        field_only = cv2.bitwise_and(combined_mask, field_mask)
        
        # Aplica ao frame
        result = frame.copy()
        
        # Aplica linhas apenas no campo
        if np.any(field_only > 0):
            lines_combined = cv2.addWeighted(line_img, 0.7, scrimmage_img, 0.7, 0)
            result[field_only > 0] = lines_combined[field_only > 0]
        
        # Adiciona texto
        cv2.putText(result, "FIRST DOWN", (fd_start[0]-50, fd_start[1]-10),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 200, 255), 2)
        
        if self.scrimmage_point:
            cv2.putText(result, "SCRIMMAGE", (scr_start[0]-50, scr_start[1]-10),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (20, 100, 200), 2)
        
        # Mostra pontos selecionados
        cv2.circle(result, self.first_down_point, 10, (0, 255, 255), -1)
        if self.scrimmage_point:
            cv2.circle(result, self.scrimmage_point, 10, (0, 0, 255), -1)
        
        # Instruções
        instructions = "Clique: 1st=FirstDown, 2nd=Scrimmage | Q=Sair | R=Reset"
        cv2.putText(result, instructions, (10, height-10),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        return result
    
    def run(self):
        """Executa a aplicação"""
        print("="*60)
        print("LINHA AMARELA NFL - VERSÃO SIMPLIFICADA")
        print("="*60)
        print("\nINSTRUÇÕES:")
        print("1. Clique na LINHA DE FIRST DOWN (onde o time precisa chegar)")
        print("2. Clique na LINHA DE SCRIMMAGE (posição atual da bola)")
        print("3. Pressione 'Q' para sair, 'R' para resetar pontos")
        print("="*60)
        
        # Cria janela e configura callback
        cv2.namedWindow('NFL Yellow Line')
        cv2.setMouseCallback('NFL Yellow Line', self.click_callback)
        
        frame_count = 0
        
        while True:
            ret, frame = self.cap.read()
            
            if not ret:
                # Reinicia vídeo
                self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                ret, frame = self.cap.read()
                if not ret:
                    break
            
            # Desenha linhas
            result = self.draw_lines(frame)
            
            # Mostra FPS
            fps = self.cap.get(cv2.CAP_PROP_FPS)
            if fps > 0:
                cv2.putText(result, f"FPS: {fps:.1f}", (10, 30),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            
            cv2.putText(result, f"Frame: {frame_count}", (10, 60),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            
            # Status dos pontos
            status = f"First Down: {'OK' if self.first_down_point else 'N/A'} | "
            status += f"Scrimmage: {'OK' if self.scrimmage_point else 'N/A'}"
            cv2.putText(result, status, (10, 90),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
            
            # Mostra resultado
            cv2.imshow('NFL Yellow Line', result)
            
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                break
            elif key == ord('r'):
                self.first_down_point = None
                self.scrimmage_point = None
                print("↻ Pontos resetados!")
        
        # Limpeza
        self.cap.release()
        cv2.destroyAllWindows()
        print("\n✓ Aplicação finalizada!")


def main():
    # Tenta encontrar um vídeo válido
    video_options = [
        'footage_line_test.mp4',
        'test_footage.mp4',
        'aerial_footage_mask.mp4'
    ]
    
    video_path = None
    for path in video_options:
        if Path(path).exists():
            # Testa se o vídeo pode ser lido
            cap = cv2.VideoCapture(path)
            if cap.isOpened() and cap.read()[0]:
                video_path = path
                cap.release()
                break
            cap.release()
    
    if not video_path:
        print("Erro: Nenhum vídeo válido encontrado!")
        print("Vídeos disponíveis:")
        for p in video_options:
            exists = "✓" if Path(p).exists() else "✗"
            print(f"  {exists} {p}")
        return
    
    try:
        app = SimpleNFLLineApp(video_path)
        app.run()
    except Exception as e:
        print(f"\nErro: {e}")
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    main()
