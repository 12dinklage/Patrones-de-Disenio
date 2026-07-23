import tkinter as tk
import random
import gc

# Configuración del lienzo
WIDTH = 800
HEIGHT = 500

class TreeType:
    def __init__(self, name: str, color: str, shape: str):
        self.name = name
        self.color = color
        self.shape = shape
        self.heavy_texture = [0] * 50000 

class TreeFactory:
    _types = {}
    @classmethod
    def get_type(cls, name: str, color: str, shape: str) -> TreeType:
        key = (name, color, shape)
        if key not in cls._types:
            cls._types[key] = TreeType(name, color, shape)
        return cls._types[key]
    @classmethod
    def clear(cls):
        cls._types.clear()

class FlyweightTree:
    def __init__(self, x: int, y: int, tree_type: TreeType):
        self.x = x
        self.y = y
        self.type = tree_type # Referencia ligera compartida

    def draw(self, canvas: tk.Canvas):
        # Dibujamos en el lienzo de tkinter usando los datos de nuestro tipo compartido
        r = 15
        if self.type.shape == "pino":
            canvas.create_polygon(self.x, self.y-25, self.x-r, self.y+10, self.x+r, self.y+10, fill=self.type.color, outline="black")
        else:
            canvas.create_oval(self.x-r, self.y-r, self.x+r, self.y+r, fill=self.type.color, outline="black")

# IMPLEMENTACIÓN SIN FLYWEIGHT
class HeavyTree:
    def __init__(self, x: int, y: int, name: str, color: str, shape: str):
        self.x = x
        self.y = y
        self.name = name
        self.color = color
        self.shape = shape
        # Cada único árbol duplica la textura pesada de forma innecesaria
        self.heavy_texture = [0] * 50000 

    def draw(self, canvas: tk.Canvas):
        r = 15
        if self.shape == "pino":
            canvas.create_polygon(self.x, self.y-25, self.x-r, self.y+10, self.x+r, self.y+10, fill=self.color, outline="black")
        else:
            canvas.create_oval(self.x-r, self.y-r, self.x+r, self.y+r, fill=self.color, outline="black")


class App:
    def __init__(self, root):
        self.root = root
        self.root.title("Simulador de Lienzo: Con vs Sin Flyweight")
        
        # Panel superior de controles
        control_panel = tk.Frame(root)
        control_panel.pack(fill=tk.X, padx=10, pady=5)
        
        tk.Label(control_panel, text="Cantidad de Árboles:").pack(side=tk.LEFT)
        self.num_trees_entry = tk.Entry(control_panel, width=6)
        self.num_trees_entry.insert(0, "400")
        self.num_trees_entry.pack(side=tk.LEFT, padx=5)
        
        btn_sin = tk.Button(control_panel, text="Pintar SIN Flyweight", command=self.run_sin_flyweight, bg="#ff9999")
        btn_sin.pack(side=tk.LEFT, padx=5)
        
        btn_con = tk.Button(control_panel, text="Pintar CON Flyweight", command=self.run_with_flyweight, bg="#99ff99")
        btn_con.pack(side=tk.LEFT, padx=5)
        
        # El lienzo de dibujo
        self.canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT, bg="#e6f2ff")
        self.canvas.pack(padx=10, pady=5)
        
        # Etiqueta de resultados
        self.info_label = tk.Label(root, text="Selecciona un método para pintar el bosque.", font=("Arial", 11, "bold"))
        self.info_label.pack(pady=5)
        
        # Datos para simulación de memoria
        self.trees_data = []

    def clear_canvas(self):
        self.canvas.delete("all")
        self.trees_data.clear()
        TreeFactory.clear()
        gc.collect()

    def generate_forest_coordinates(self, count):
        # Genera coordenadas aleatorias y tipos de árboles aleatorios
        types_pool = [
            ("Pino de Invierno", "#2d5a27", "pino"),
            ("Roble Dorado", "#e5a93b", "roble"),
            ("Cerezo Rosa", "#ffb3d9", "roble"),
            ("Secuoya", "#553311", "pino")
        ]
        return [(random.randint(30, WIDTH-30), random.randint(30, HEIGHT-120), random.choice(types_pool)) for _ in range(count)]

    def run_sin_flyweight(self):
        self.clear_canvas()
        count = int(self.num_trees_entry.get())
        coords = self.generate_forest_coordinates(count)
        
        # Plantamos árboles pesados e independientes
        for x, y, (name, color, shape) in coords:
            tree = HeavyTree(x, y, name, color, shape)
            self.trees_data.append(tree)
            tree.draw(self.canvas)
            
        # Estimación de memoria: Cada árbol guarda un array pesado en RAM
        memoria_total = count * 0.4  # Aproximadamente 0.4 MB por objeto en esta simulación
        self.info_label.config(text=f"SIN FLYWEIGHT: {count} árboles dibujados en el lienzo.\nMemoria RAM aproximada de Texturas: {memoria_total:.1f} MB (Cada árbol tiene su propia copia pesada)")
        self.draw_memory_bar(memoria_total, "red")

    def run_with_flyweight(self):
        self.clear_canvas()
        count = int(self.num_trees_entry.get())
        coords = self.generate_forest_coordinates(count)
        
        # Plantamos árboles ligeros con Flyweight
        for x, y, (name, color, shape) in coords:
            # La fábrica se asegura de que solo se creen un máximo de 4 tipos de árboles en memoria
            tree_type = TreeFactory.get_type(name, color, shape)
            tree = FlyweightTree(x, y, tree_type)
            self.trees_data.append(tree)
            tree.draw(self.canvas)
            
        # Estimación de memoria: Solo se crearon 4 tipos pesados en memoria. Los objetos Tree son ligeros (0.001 MB)
        memoria_total = (4 * 0.4) + (count * 0.001)
        self.info_label.config(text=f"CON FLYWEIGHT: {count} árboles dibujados en el lienzo.\nMemoria RAM aproximada de Texturas: {memoria_total:.1f} MB (Solo 4 texturas únicas en caché compartida)")
        self.draw_memory_bar(memoria_total, "green")

    def draw_memory_bar(self, value, color):
        # Añade una barra de progreso visual en el lienzo para ver el peso de memoria
        max_value = 200.0 # Techo de escala para la gráfica
        bar_width = min((value / max_value) * (WIDTH - 100), WIDTH - 100)
        
        # Dibujar fondo de barra de carga
        self.canvas.create_rectangle(50, HEIGHT-40, WIDTH-50, HEIGHT-20, fill="#ffffff", outline="#aaaaaa")
        # Dibujar relleno de barra de uso
        self.canvas.create_rectangle(50, HEIGHT-40, 50+bar_width, HEIGHT-20, fill=color, outline="")
        self.canvas.create_text(WIDTH/2, HEIGHT-30, text=f"RAM estimando el peso de las texturas cargadas: {value:.2f} MB", fill="black", font=("Arial", 9, "bold"))


if __name__ == "__main__":
    root = tk.Tk()
    app = App(root)
    root.mainloop()

