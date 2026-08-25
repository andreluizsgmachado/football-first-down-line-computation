"""
Versão para Servidor - Linha Amarela NFL
Esta versão funciona sem interface gráfica e gera um vídeo de saída
"""

import cv2
import numpy as np
from pathlib import Path


class NFLLineServer:
    """Aplicação para servidor sem GUI"""
    
    def __init__(self, video_path, first_down_x_ratio=0.3, scrimmage_x_ratio=0.5):
        """
        Inicializa a aplicação
        
        Args:
            video_path: Caminho do vídeo de entrada
            first_down_x_ratio: Posição X da linha de first down (0-1)
            scrimmage_x_ratio: Posição X da linha de scrimmage (0-1)
        """
        self.video_path = video_path
        self.cap = cv2.VideoCapture(video_path)
        
        # Lê primeiro frame para configuração
        ret, frame = self.cap.read()
        if not ret:
            raise Exception("Não foi possível ler o vídeo")
        
        self.frame_shape = frame.shape[:2]
        self.hsv_low = np.array([35, 40, 40])
        self.hsv_high = np.array([85, 255, 255])
        
        # Configura posições das linhas baseado em ratios
        height, width = frame.shape[:2]
        self.first_down_point = (int(width * first_down_x_ratio), int(height * 0.6))
        self.scrimmage_point = (int(width * scrimmage_x_ratio), int(height * 0.6))
        
        # Configura homografia
        self.setup_homography(frame.shape)
        
        print(f"✓ Vídeo carregado: {video_path}")
        print(f"  Resolução: {width}x{height}")
        print(f"  First Down: x={first_down_x_ratio:.1%}")
        print(f"  Scrimmage: x={scrimmage_x_ratio:.1%}")
        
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
    
    def draw_lines(self, frame):
        """Desenha as linhas no frame"""
        height, width = frame.shape[:2]
        inv_H = cv2.invert(self.H)[1]
        
        # Transforma pontos para o modelo
        fd_model = cv2.perspectiveTransform(
            np.array([[self.first_down_point]], dtype=np.float32), 
            self.H
        )[0][0]
        
        scr_model = cv2.perspectiveTransform(
            np.array([[self.scrimmage_point]], dtype=np.float32), 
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
        cv2.putText(result, "SCRIMMAGE", (scr_start[0]-50, scr_start[1]-10),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (20, 100, 200), 2)
        
        return result
    
    def process_video(self, output_path='output_nfl_line.mp4', max_frames=None):
        """
        Processa o vídeo e salva com as linhas
        
        Args:
            output_path: Caminho do vídeo de saída
            max_frames: Número máximo de frames para processar (None = todos)
        """
        # Configura writer
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        fps = self.cap.get(cv2.CAP_PROP_FPS)
        if fps <= 0:
            fps = 30
        
        frame_size = (self.frame_shape[1], self.frame_shape[0])
        out = cv2.VideoWriter(output_path, fourcc, fps, frame_size)
        
        print(f"\n✓ Processando vídeo...")
        print(f"  Saída: {output_path}")
        print(f"  FPS: {fps}")
        print(f"  Frames máx: {max_frames if max_frames else 'todos'}")
        
        frame_count = 0
        processed = 0
        
        while True:
            ret, frame = self.cap.read()
            
            if not ret:
                print("  Fim do vídeo atingido")
                break
            
            # Desenha linhas
            result = self.draw_lines(frame)
            
            # Salva frame
            out.write(result)
            
            processed += 1
            if processed % 30 == 0:
                print(f"  Processados: {processed} frames")
            
            if max_frames and processed >= max_frames:
                print(f"  Limite de {max_frames} frames atingido")
                break
        
        # Limpeza
        self.cap.release()
        out.release()
        
        print(f"\n✓ Vídeo processado com sucesso!")
        print(f"  Total: {processed} frames")
        print(f"  Arquivo: {output_path}")
        
        return output_path


def main():
    print("="*60)
    print("LINHA AMARELA NFL - VERSÃO SERVIDOR")
    print("="*60)
    
    # Tenta encontrar um vídeo válido
    video_options = [
        'footage_line_test.mp4',
        'aerial_footage_mask.mp4',
    ]
    
    video_path = None
    for path in video_options:
        if Path(path).exists():
            cap = cv2.VideoCapture(path)
            if cap.isOpened() and cap.read()[0]:
                video_path = path
                cap.release()
                break
            cap.release()
    
    if not video_path:
        print("\nErro: Nenhum vídeo válido encontrado!")
        print("Vídeos disponíveis:")
        for p in video_options:
            exists = "✓" if Path(p).exists() else "✗"
            print(f"  {exists} {p}")
        return
    
    try:
        # Cria aplicação com posições personalizáveis
        # first_down_x_ratio=0.3 significa 30% da largura da esquerda
        # scrimmage_x_ratio=0.5 significa 50% da largura da esquerda
        app = NFLLineServer(
            video_path, 
            first_down_x_ratio=0.4,  # Primeira linha amarela
            scrimmage_x_ratio=0.6     # Segunda linha marrom
        )
        
        # Processa vídeo (opcionalmente limite os frames para teste rápido)
        output_file = app.process_video(
            output_path='nfl_yellow_line_output.mp4',
            max_frames=300  # Processa 300 frames (~10 segundos a 30fps)
        )
        
        print("\n" + "="*60)
        print("SUCESSO!")
        print("="*60)
        print(f"Vídeo com linha amarela gerado: {output_file}")
        print("\nPara personalizar:")
        print("  - first_down_x_ratio: posição da linha amarela (0-1)")
        print("  - scrimmage_x_ratio: posição da linha marrom (0-1)")
        print("="*60)
        
    except Exception as e:
        print(f"\nErro: {e}")
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    main()
