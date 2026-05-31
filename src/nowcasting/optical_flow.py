import numpy as np
import matplotlib.pyplot as plt
import cv2

try:
    from pysteps.motion.lucaskanade import dense_lucaskanade
    PYSTEPS_AVAILABLE = True
except ImportError:
    PYSTEPS_AVAILABLE = False
    print("Avviso: libreria pysteps non installata. Verrà usato OpenCV (Farneback) come fallback.")

def compute_optical_flow(frame1, frame2, method="pysteps"):
    """
    Calcola l'optical flow (campo di vettori del moto) tra due frame consecutivi.
    I frame dovrebbero essere matrici numpy 2D (es. riflettività radar, o temperature IR).
    
    Args:
        frame1: numpy array 2D al tempo T-1
        frame2: numpy array 2D al tempo T
        method: "pysteps" (Lucas-Kanade) o "opencv" (Farneback)
        
    Returns:
        V: Campo vettoriale del moto (shape: 2 x height x width, [U, V])
    """
    # Gestione di possibili valori NaN (comuni nei dati meteo)
    if np.isnan(frame1).any() or np.isnan(frame2).any():
        frame1 = np.nan_to_num(frame1, nan=0.0)
        frame2 = np.nan_to_num(frame2, nan=0.0)

    if method == "pysteps" and PYSTEPS_AVAILABLE:
        # Pysteps richiede l'input come un array tridimensionale (time, y, x)
        input_data = np.stack([frame1, frame2])
        # Ritorna [u, v] (x-disp, y-disp)
        V = dense_lucaskanade(input_data)
        return V
    
    else:
        # Fallback a OpenCV
        # Normalizziamo i dati tra 0 e 255 per OpenCV
        f1_norm = cv2.normalize(frame1, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)
        f2_norm = cv2.normalize(frame2, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)
        
        flow = cv2.calcOpticalFlowFarneback(f1_norm, f2_norm, None, 
                                            pyr_scale=0.5, levels=3, winsize=15, 
                                            iterations=3, poly_n=5, poly_sigma=1.2, flags=0)
        
        # Riordina in [u, v] coerentemente con pysteps -> [2, H, W]
        u = flow[..., 0]
        v = flow[..., 1]
        V = np.stack([u, v])
        return V

def extrapolate_frame(frame, velocity_field, num_steps=1):
    """
    Estrapola i frame successivi utilizzando il campo di velocità e un'advezione semi-lagrangiana
    o, in modo più semplice, una deformazione spaziale tramite remap.
    """
    # Implementazione basica usando opencv remap
    h, w = frame.shape
    x, y = np.meshgrid(np.arange(w), np.arange(h))
    
    u = velocity_field[0]
    v = velocity_field[1]
    
    # Per estrapolare in avanti, calcoliamo dove l'oggetto al punto (x,y) andrà a finire.
    # In una implementazione backwards (più stabile per remap), chiediamo: 
    # "chi c'era nel punto (x,y) al tempo precedente?"
    # Qui usiamo un approccio semplificato lineare per mostrare il concetto.
    
    extrapolated_frames = []
    
    for step in range(1, num_steps + 1):
        map_x = (x - u * step).astype(np.float32)
        map_y = (y - v * step).astype(np.float32)
        
        # Applica il remap
        next_frame = cv2.remap(frame, map_x, map_y, interpolation=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        extrapolated_frames.append(next_frame)
        
    return extrapolated_frames

def plot_flow(frame, V, step=10):
    """Visualizza il campo vettoriale sovrapposto all'immagine."""
    plt.figure(figsize=(8, 8))
    plt.imshow(frame, cmap='gray', origin='lower')
    
    u = V[0]
    v = V[1]
    
    h, w = frame.shape
    y, x = np.mgrid[0:h:step, 0:w:step]
    
    plt.quiver(x, y, u[0:h:step, 0:w:step], v[0:h:step, 0:w:step], color='red', scale=50)
    plt.title("Campo di Velocità (Optical Flow)")
    plt.show()

if __name__ == "__main__":
    # Test su array sintetici
    # Creiamo una "nuvola" (cerchio) che si muove verso destra
    size = 100
    frame1 = np.zeros((size, size))
    cv2.circle(frame1, (30, 50), 15, 1.0, -1)
    
    frame2 = np.zeros((size, size))
    cv2.circle(frame2, (40, 50), 15, 1.0, -1) # Si è spostato di 10px a destra
    
    V = compute_optical_flow(frame1, frame2, method="opencv")
    
    predictions = extrapolate_frame(frame2, V, num_steps=2)
    
    fig, axes = plt.subplots(1, 4, figsize=(16, 4))
    axes[0].imshow(frame1, cmap="gray", origin='lower'); axes[0].set_title("T-1")
    axes[1].imshow(frame2, cmap="gray", origin='lower'); axes[1].set_title("T (Current)")
    axes[2].imshow(predictions[0], cmap="gray", origin='lower'); axes[2].set_title("T+1 (Pred)")
    axes[3].imshow(predictions[1], cmap="gray", origin='lower'); axes[3].set_title("T+2 (Pred)")
    for ax in axes: ax.axis('off')
    plt.tight_layout()
    plt.savefig("optical_flow_test.png")
    print("Test completato. Immagine salvata: optical_flow_test.png")