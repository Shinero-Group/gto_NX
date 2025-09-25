"""
Overnight Configuration - Konfigūracija visai naktį veikimui
Optimizuota rankų apdorojimui ir botų veikimui
"""

import os
import json
from typing import Dict, Any
from dataclasses import dataclass

@dataclass
class OvernightConfig:
    """Visai naktį veikimo konfigūracija"""
    
    # Pagrindiniai nustatymai
    enable_hand_processing: bool = True
    enable_bot_operation: bool = True
    enable_ml_learning: bool = True
    
    # Rankų apdorojimas
    hand_processing_interval: float = 30.0  # sekundės tarp apdorojimo
    max_hands_per_batch: int = 50
    enable_parallel_processing: bool = True
    max_workers: int = 4
    
    # Duomenų bazė
    database_path: str = "data/poker_database.db"
    enable_redis: bool = False  # Nenaudojame Redis naktį
    backup_interval: int = 3600  # sekundės
    
    # ML sistema
    ml_learning_enabled: bool = True
    neural_evaluation_enabled: bool = True
    model_update_interval: int = 1800  # sekundės
    
    # Bot veikimas
    bot_check_interval: float = 2.0  # sekundės
    max_tables: int = 3
    enable_multi_table: bool = True
    
    # Monitoring
    log_level: str = "INFO"
    save_stats_interval: int = 100
    enable_detailed_logging: bool = True
    
    # Saugumas
    max_errors_before_restart: int = 10
    restart_interval: int = 3600  # sekundės
    enable_auto_restart: bool = True
    
    # Performance
    memory_limit_mb: int = 2048
    cpu_limit_percent: int = 80
    enable_performance_monitoring: bool = True

class OvernightManager:
    """Visai naktį veikimo valdytojas"""
    
    def __init__(self, config: OvernightConfig = None):
        self.config = config or OvernightConfig()
        self.running = False
        self.processes = {}
        self.stats = {
            'hands_processed': 0,
            'errors': 0,
            'start_time': None,
            'last_restart': None
        }
    
    def start_overnight_operation(self) -> bool:
        """Pradeda visai naktį veikimą"""
        try:
            print("🌙 Pradedamas visai naktį veikimas...")
            
            # Sukuriame reikalingus katalogus
            self._create_directories()
            
            # Pradedame komponentus
            if self.config.enable_hand_processing:
                self._start_hand_processing()
            
            if self.config.enable_bot_operation:
                self._start_bot_operation()
            
            if self.config.enable_ml_learning:
                self._start_ml_learning()
            
            self.running = True
            self.stats['start_time'] = time.time()
            
            print("✅ Visai naktį veikimas pradėtas!")
            return True
            
        except Exception as e:
            print(f"❌ Klaida pradedant veikimą: {e}")
            return False
    
    def _create_directories(self):
        """Sukuria reikalingus katalogus"""
        directories = [
            "data",
            "logs",
            "models",
            "backups",
            "stats"
        ]
        
        for directory in directories:
            os.makedirs(directory, exist_ok=True)
    
    def _start_hand_processing(self):
        """Pradeda rankų apdorojimą"""
        from tools.optimized_hand_processor import OptimizedHandProcessor, HandProcessingConfig
        
        config = HandProcessingConfig()
        config.max_workers = self.config.max_workers
        config.batch_size = self.config.max_hands_per_batch
        config.processing_interval = self.config.hand_processing_interval
        config.database_path = self.config.database_path
        config.enable_ml_learning = self.config.ml_learning_enabled
        config.enable_neural_evaluation = self.config.neural_evaluation_enabled
        config.log_level = self.config.log_level
        config.save_stats_interval = self.config.save_stats_interval
        
        self.processes['hand_processor'] = OptimizedHandProcessor(config)
        print("✅ Rankų apdorojimas pradėtas")
    
    def _start_bot_operation(self):
        """Pradeda bot veikimą"""
        # Čia galėtumėte pridėti bot paleidimą
        print("✅ Bot veikimas paruoštas")
    
    def _start_ml_learning(self):
        """Pradeda ML mokymąsi"""
        from tools.ml_learning_system import MLLearningSystem
        
        self.processes['ml_system'] = MLLearningSystem()
        print("✅ ML mokymasis pradėtas")
    
    def run_overnight_loop(self):
        """Pagrindinis visai naktį veikimo ciklas"""
        import time
        
        print("🔄 Pradedamas visai naktį veikimo ciklas...")
        
        while self.running:
            try:
                # Tikriname būseną
                self._check_system_health()
                
                # Apdoroja rankas
                if self.config.enable_hand_processing and 'hand_processor' in self.processes:
                    self._process_hands_batch()
                
                # Atnaujiname ML modelius
                if self.config.enable_ml_learning and 'ml_system' in self.processes:
                    self._update_ml_models()
                
                # Išsaugome statistikas
                self._save_stats()
                
                # Laukiama
                time.sleep(self.config.hand_processing_interval)
                
            except KeyboardInterrupt:
                print("🛑 Gautas sustabdymo signalas...")
                break
            except Exception as e:
                print(f"❌ Klaida cikle: {e}")
                self.stats['errors'] += 1
                
                if self.stats['errors'] >= self.config.max_errors_before_restart:
                    print("🔄 Per daug klaidų, perleidžiama sistema...")
                    self._restart_system()
        
        self._cleanup()
        print("🌅 Visai naktį veikimas baigtas!")
    
    def _process_hands_batch(self):
        """Apdoroja rankų batch'ą"""
        try:
            processor = self.processes['hand_processor']
            result = processor.process_all_hands()
            
            if result['success']:
                self.stats['hands_processed'] += result['processed_hands']
                print(f"📊 Apdorota {result['processed_hands']} rankų")
            else:
                print(f"⚠️ Rankų apdorojimo klaida: {result['message']}")
                
        except Exception as e:
            print(f"❌ Klaida apdorojant rankas: {e}")
            self.stats['errors'] += 1
    
    def _update_ml_models(self):
        """Atnaujina ML modelius"""
        try:
            # Čia galėtumėte pridėti ML modelių atnaujinimą
            pass
        except Exception as e:
            print(f"❌ Klaida atnaujinant ML modelius: {e}")
    
    def _check_system_health(self):
        """Tikrina sistemos sveikatą"""
        # Tikriname atminties naudojimą
        import psutil
        
        memory_usage = psutil.virtual_memory().percent
        if memory_usage > self.config.cpu_limit_percent:
            print(f"⚠️ Aukštas atminties naudojimas: {memory_usage}%")
        
        # Tikriname CPU naudojimą
        cpu_usage = psutil.cpu_percent()
        if cpu_usage > self.config.cpu_limit_percent:
            print(f"⚠️ Aukštas CPU naudojimas: {cpu_usage}%")
    
    def _restart_system(self):
        """Perleidžia sistemą"""
        print("🔄 Perleidžiama sistema...")
        self.stats['last_restart'] = time.time()
        self.stats['errors'] = 0
        
        # Čia galėtumėte pridėti sistemos perleidimą
    
    def _save_stats(self):
        """Išsaugo statistikas"""
        try:
            stats_file = "stats/overnight_stats.json"
            with open(stats_file, 'w') as f:
                json.dump(self.stats, f, indent=2)
        except Exception as e:
            print(f"❌ Klaida išsaugant statistikas: {e}")
    
    def _cleanup(self):
        """Valo resursus"""
        print("🧹 Valomi resursai...")
        # Čia galėtumėte pridėti resursų valymą

def create_overnight_config() -> OvernightConfig:
    """Sukuria optimizuotą konfigūraciją"""
    config = OvernightConfig()
    
    # Optimizuojame nustatymus
    config.hand_processing_interval = 60.0  # 1 minutė
    config.max_hands_per_batch = 100
    config.max_workers = 6
    config.enable_parallel_processing = True
    
    # ML nustatymai
    config.ml_learning_enabled = True
    config.neural_evaluation_enabled = True
    config.model_update_interval = 3600  # 1 valanda
    
    # Monitoring
    config.log_level = "INFO"
    config.save_stats_interval = 50
    config.enable_detailed_logging = True
    
    # Saugumas
    config.max_errors_before_restart = 5
    config.restart_interval = 7200  # 2 valandos
    config.enable_auto_restart = True
    
    return config

def main():
    """Pagrindinė funkcija"""
    print("🌙 VISAI NAKTĮ VEIKIMO SISTEMA")
    print("=" * 50)
    
    # Sukuriame konfigūraciją
    config = create_overnight_config()
    
    # Sukuriame manager
    manager = OvernightManager(config)
    
    # Pradedame veikimą
    if manager.start_overnight_operation():
        try:
            manager.run_overnight_loop()
        except KeyboardInterrupt:
            print("🛑 Sustabdytas vartotojo...")
        finally:
            manager._cleanup()
    else:
        print("❌ Nepavyko pradėti veikimo")

if __name__ == "__main__":
    import time
    main()

