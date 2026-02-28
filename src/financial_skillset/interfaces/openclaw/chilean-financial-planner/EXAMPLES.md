# Examples

## Prompt -> Bridge Command

### 1) Young Professional

Prompt:
```
Tengo 28 anos, ingreso 2M CLP, gasto 1.2M CLP y ahorro 3M CLP. Quiero plan para retiro y pie de vivienda.
```

Command:
```bash
python src/financial_skillset/interfaces/openclaw/chilean-financial-planner/scripts/run_financial_planner_flow.py \
  --scenario chile_young_professional \
  --mcp-url http://127.0.0.1:3108/mcp \
  --output /tmp/young_professional_flow.json
```

### 2) Family Builder

Prompt:
```
Tengo 35 anos, 2 cargas, ingreso 4M CLP y quiero financiar educacion de hijos a 10 anos.
```

Command:
```bash
python src/financial_skillset/interfaces/openclaw/chilean-financial-planner/scripts/run_financial_planner_flow.py \
  --scenario chile_family_builder \
  --mcp-url http://127.0.0.1:3108/mcp \
  --output /tmp/family_builder_flow.json
```

### 3) Pre-Retiree

Prompt:
```
Tengo 52 anos, ahorro acumulado 75M CLP y quiero un puente de jubilacion en 13 anos.
```

Command:
```bash
python src/financial_skillset/interfaces/openclaw/chilean-financial-planner/scripts/run_financial_planner_flow.py \
  --scenario chile_pre_retiree \
  --mcp-url http://127.0.0.1:3108/mcp \
  --output /tmp/pre_retiree_flow.json
```

## Artifact Scripts (No Advisory Logic)

From a successful MCP output:

```bash
python src/financial_skillset/interfaces/openclaw/chilean-financial-planner/scripts/render_projection_chart.py \
  --input /tmp/monte_carlo_projection_output.json \
  --output /tmp/projection_chart.json

python src/financial_skillset/interfaces/openclaw/chilean-financial-planner/scripts/export_action_plan_csv.py \
  --input /tmp/action_plan_output.json \
  --output /tmp/action_plan.csv

python src/financial_skillset/interfaces/openclaw/chilean-financial-planner/scripts/build_goal_dashboard.py \
  --input /tmp/dashboard_input.json \
  --output /tmp/dashboard.md
```
