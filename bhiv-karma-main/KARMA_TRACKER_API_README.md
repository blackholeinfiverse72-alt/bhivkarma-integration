# Karma Tracker API

This is the API service for tracking user karma in the BHIV system. It provides endpoints for updating and retrieving user karma scores based on various actions.

## Getting Started

### Prerequisites

Make sure you have Python 3.7+ installed and the required dependencies:

```bash
pip install -r requirements.txt
```

### Running the Service

To start the Karma Tracker API service:

```bash
python karma_tracker_api.py
```

By default, the service will run on `http://localhost:8006`. You can customize the host and port:

```bash
python karma_tracker_api.py --host 0.0.0.0 --port 8006
```

## API Endpoints

### Update Karma

```
POST /update_karma
```

**Request Body:**
```json
{
  "user_id": "string",
  "action_type": "string",
  "value": "number"
}
```

**Response:**
```json
{
  "user_id": "string",
  "karma_score": "number",
  "last_update": "ISO timestamp",
  "source_action": "string"
}
```

### Get Karma

```
GET /get_karma?user_id={user_id}
```

**Response:**
```json
{
  "user_id": "string",
  "karma_score": "number",
  "last_update": "ISO timestamp",
  "source_action": "string"
}
```

### Create Karmic Debt (Rnanubandhan)

```
POST /rnanubandhan/create
```

**Request Body:**
```json
{
  "source_user": "string",
  "target_user": "string",
  "debt_type": "string",
  "karma_balance": "number",
  "description": "string (optional)",
  "source_action": "string (optional)"
}
```

**Response:**
```json
{
  "source_user": "string",
  "target_user": "string",
  "debt_type": "string",
  "karma_balance": "number",
  "description": "string",
  "source_action": "string",
  "scripture_reference": {
    "text": "string",
    "verse": "string",
    "translation": "string"
  },
  "status": "string",
  "created_at": "ISO timestamp",
  "updated_at": "ISO timestamp"
}
```

### Resolve Karmic Debt

```
POST /rnanubandhan/resolve
```

**Request Body:**
```json
{
  "debt_id": "string",
  "resolution_method": "string",
  "resolver_user": "string (optional)"
}
```

**Response:**
```json
{
  "status": "string",
  "message": "string",
  "debt_record": {
    // Debt record details
  }
}
```

### Transfer Karmic Debt

```
POST /rnanubandhan/transfer
```

**Request Body:**
```json
{
  "debt_id": "string",
  "new_target_user": "string"
}
```

**Response:**
```json
{
  "status": "string",
  "message": "string",
  "debt_record": {
    // Debt record details
  }
}
```

### View User Karmic Debts

```
GET /rnanubandhan/view/{user_id}
```

**Response:**
```json
{
  "debts_owed": [
    // Array of debt records user owes
  ],
  "debts_due": [
    // Array of debt records owed to user
  ]
}
```

### Get Karmic Debt Summary

```
GET /rnanubandhan/summary/{user_id}
```

**Response:**
```json
{
  "user_id": "string",
  "total_karma_owed": "number",
  "total_karma_due": "number",
  "net_karma_balance": "number",
  "active_debts_owed": "number",
  "active_debts_due": "number",
  "karmic_status": "string"
}
```

### Health Check

```
GET /health
```

## Valid Action Types

### Standard Action Types
1. `learning_task_completed` - User completes a learning task (+10 karma)
2. `suggestion_provided` - Agent provides a suggestion (+5 karma)
3. `task_skipped` - User skips a task (-2 karma)
4. `voice_interaction` - User interacts via voice interface (+3 karma)
5. `agent_suggestion_provided` - Agent provides personalized suggestion (+5 karma)

### Vedic Action Types
6. `spiritual_practice` - Engaging in meditation, prayer, or other spiritual disciplines
7. `ritual_observance` - Performing prescribed religious rituals and ceremonies
8. `philosophical_inquiry` - Seeking wisdom through study and contemplation
9. `metaphysical_contemplation` - Deep reflection on the nature of reality and existence
10. `devotional_singing` - Chanting sacred texts and hymns with devotion
11. `spiritual_realization` - Achieving insights into the nature of the Self and reality
12. `worldly_wellbeing` - Actions that promote material prosperity and health
13. `self_discipline` - Practicing self-control and restraint
14. `devotional_practice` - Cultivating devotion and surrender to the divine
15. `self_affirmation` - Recognizing one's divine nature and cosmic identity
16. `ethical_conduct` - Following moral principles and righteous behavior
17. `truthfulness` - Speaking and living in accordance with truth
18. `karmic_law` - Understanding and accepting the law of cause and effect
19. `personal_responsibility` - Taking ownership of one's actions and their consequences
20. `non_violence` - Practicing ahimsa in thought, word, and deed
21. `dharma_understanding` - Comprehending one's duty and righteous path
22. `cosmic_law` - Recognizing universal principles and natural order

## Vedic Reference Integration

The Karma Tracker API now includes comprehensive Vedic reference integration, providing cross-checks across:

### Vedic Text Categories
1. **Vedas** (4 texts): Ṛgveda, Sāmaveda, Yajurveda, Atharvaveda
2. **Upanishads** (8 texts): Kaṭhopaniṣad, Chāndogya Upaniṣad, Bṛhadāraṇyaka Upaniṣad, Īśāvāsya Upaniṣad, Māṇḍūkya Upaniṣad, Praśna Upaniṣad, Muṇḍaka Upaniṣad, Taittirīya Upaniṣad
3. **Smritis** (6 texts): Manusmṛti, Yājñavalkya Smṛti, Nārada Smṛti, Parāśara Smṛti, Viṣṇu Smṛti, Yājñavalkya Smṛti - Dharma
4. **Brāhmaṇas** (2 texts): Śatapatha Brāhmaṇa, Aitareya Brāhmaṇa
5. **Āraṇyakas** (2 texts): Aitareya Āraṇyaka, Kauṣītaki Āraṇyaka

### Cross-Textual References
Each action type is mapped to relevant scriptural references across multiple Vedic text categories, providing a comprehensive understanding of the karmic implications of each action based on ancient wisdom.

For example, the `spiritual_practice` action type references verses from:
- Ṛgveda (RV 1.1.1)
- Sāmaveda (SV 1.1.1.1)
- Kaṭhopaniṣad (KU 1.2.20)
- Māṇḍūkya Upaniṣad (MU 7)
- Aitareya Āraṇyaka (AA 1.2.1)

This cross-referencing ensures that the karmic evaluation is grounded in a holistic understanding of Vedic teachings.

## Debt Types

### Karmic Debt Types
1. `karmic_debt` - Debt arising from negative actions that create karmic consequences
2. `moral_obligation` - Debt arising from moral or ethical transgressions
3. `spiritual_debt` - Debt to spiritual teachers, traditions, or divine principles
4. `educational_debt` - Debt to teachers and knowledge providers
5. `service_debt` - Debt for services received but not yet reciprocated
6. `gratitude_debt` - Debt of gratitude for kindness, support, or blessings received

### Resolution Methods
1. `karma_repayment` - Repaying debt through positive karma actions
2. `service_rendered` - Resolving debt through direct service to the creditor
3. `spiritual_practice` - Resolving debt through spiritual disciplines and practices
4. `mediation` - Resolving debt through third-party mediation
5. `time_lapse` - Debt naturally diminishes over time

## Event Propagation

The Karma Tracker emits events for consumption by the Bucket service. These events are logged to `logs/karma_events.log`.

## Integration with BHIV Core

The BHIV Core system uses the Karma Client (`core/karma_client.py`) to communicate with this API service. Make sure this service is running when using karma-related features in BHIV Core.

## File Upload Security

The system now includes robust file validation for all upload endpoints:

### Supported File Types and Size Limits
- **Images**: .jpg, .jpeg, .png (Max 10 MB)
- **Documents**: .pdf (Max 20 MB)
- **Audio**: .wav, .mp3 (Max 50 MB)
- **Text**: .txt (Max 5 MB)

All file uploads are validated for both file type and size before processing. Invalid files will result in a 400 Bad Request response with a descriptive error message.

## Testing

The Karma Tracker API includes comprehensive unit and integration tests:

```bash
# Run all tests
python -m pytest tests/test_karma_computation.py tests/test_rnanubandhan_manager.py tests/test_rnanubandhan_endpoints.py tests/test_vedic_karma_mapper.py -v

# Run specific test suites
python -m pytest tests/test_karma_computation.py -v
python -m pytest tests/test_rnanubandhan_manager.py -v
python -m pytest tests/test_rnanubandhan_endpoints.py -v
python -m pytest tests/test_vedic_karma_mapper.py -v
```