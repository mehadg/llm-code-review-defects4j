# Chart Bug Localization Results

## Dataset
- Project: JFreeChart
- Bugs evaluated: 26 bugs (Chart_1 to Chart_26)
- Models: llama3, mistral:7b-instruct
- Total evaluations: 34 (some bugs skipped due to missing data)

## Accuracy Results

| Model | Bugs Evaluated | ±5 Lines | ±10 Lines | Avg Distance |
|-------|---------------|----------|-----------|--------------|
| llama3 | 17/26 | 17.6% | 29.4% | 167 lines |
| mistral:7b-instruct | 17/26 | 5.9% | 5.9% | 285 lines |

## Best Performers
- Chart_10: Both models identified line 65-66 (exact match)
- Chart_24: llama3 identified line 126 (exact match)
- Chart_22: llama3 within 3 lines of bug

## Worst Performers
- Chart_1: mistral off by 1600 lines
- Chart_12: Both models off by 400+ lines
- Chart_8: Both models off by 454 lines

## Conclusion
- llama3 outperforms mistral significantly
- Both models struggle with complex bugs
- Accuracy is low compared to traditional fault localization tools
