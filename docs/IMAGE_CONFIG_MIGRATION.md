# Image Area Config Migration to Database

## Setup Steps

1. **Install dependencies** (if not already installed):
   ```bash
   pip install sqlalchemy
   ```

2. **Run the seeder script** to populate default configurations:
   ```bash
   python scripts/seed_image_configs.py
   ```

3. **Verify configurations**:
   ```bash
   # Using CLI
   python main.py image get_configs
   
   # Or using HTTP API
   curl http://localhost:8000/image/get_configs
   ```

## Usage

The configurations are now stored in the database and can be:
- Retrieved using `ImageConfigService().get_config(name)`
- Updated using `ImageConfigService().update_config(name, coordinates)`
- Listed using `ImageConfigService().get_all_configs()`

## Notes

- Default values from `IMAGE_AREA_CONFIG` are seeded on first run
- The `config.py` file still contains IMAGE_AREA_CONFIG as a fallback/reference
- Configurations can be managed through the database directly or via the service layer
