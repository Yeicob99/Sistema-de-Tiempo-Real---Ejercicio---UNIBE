import time
import random

class ErrorSistemaRT(Exception):
    def __init__(self, mensaje):
        super().__init__(mensaje)
        self.momento = time.time()

class ErrorHardware(ErrorSistemaRT):
    def __init__(self, mensaje, critico=False):
        super().__init__(mensaje)
        self.critico = critico

class ViolacionTiempo(ErrorSistemaRT):
    pass

class ValorFueraDeRango(ErrorSistemaRT):
    pass

class Sensor:
    def leer(self):
        # Simulación de latencia y fallos aleatorios
        time.sleep(random.uniform(0.02, 0.12))
        
        if random.random() < 0.1:
            raise IOError("Fallo de bus I2C")
        
        return random.uniform(10.0, 180.0)

class ProcesadorControl:
    def __init__(self):
        self.sensor = Sensor()
        self.limite_ms = 100
        self.ejecutando = True

    def procesar(self, id_ciclo):
        inicio = time.time()
        print(f"\nCiclo de Control #{id_ciclo}")
        
        try:
            temp = self.lectura_robusta()
            
            if temp > 140.0:
                raise ValorFueraDeRango(f"Sobrecalentamiento: {temp:.2f}C")
            
            # Control de tiempo real (Deadline)
            latencia = (time.time() - inicio) * 1000
            if latencia > self.limite_ms:
                raise ViolacionTiempo(f"Deadline excedido: {latencia:.1f}ms")
            
            print(f"Estado: Normal | Temp: {temp:.2f}C | Latencia: {latencia:.1f}ms")

        except ErrorHardware as e:
            if e.critico:
                print(f"ERROR CRITICO: {e}. Abortando...")
                self.ejecutando = False
            else:
                print(f"AVISO: {e}")
        
        except ValorFueraDeRango as e:
            print(f"ALERTA: {e}. Activando ventilación.")
        
        except ViolacionTiempo as e:
            print(f"TIEMPO: {e}. Carga excesiva detectada.")
            
        except Exception as e:
            print(f"ERROR NO DEFINIDO: {e}")
        
        finally:
            self.limpieza()

    def lectura_robusta(self):
        for intento in range(1, 4):
            try:
                return self.sensor.leer()
            except IOError:
                print(f"Reintento {intento}/3...")
        
        raise ErrorHardware("Sensor inaccesible tras reintentos", critico=True)

    def limpieza(self):
        # Liberación de recursos o logging
        pass

if __name__ == "__main__":
    sistema = ProcesadorControl()
    
    for i in range(1, 11):
        if not sistema.ejecutando:
            break
        sistema.procesar(i)
        time.sleep(0.3)
    
    print("\nEjecución finalizada.")