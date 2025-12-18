import { useState, useRef, useCallback, useEffect } from 'react'
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell, ReferenceLine } from 'recharts'
import './App.css'

interface TaskPrediction {
  task: string
  probability: number
  is_toxic: boolean
}

interface PredictResponse {
  smiles: string
  is_valid: boolean
  predictions: TaskPrediction[] | null
  error: string | null
  latency_ms: number
}

interface PredictionHistory {
  smiles: string
  timestamp: number
  toxicCount: number
  totalEndpoints: number
}

// Model metadata for display
const MODEL_INFO = {
  name: 'ToxGCN',
  version: '1.0',
  architecture: 'Graph Convolutional Network (3 layers)',
  dataset: 'Tox21 (12 endpoints)',
  trainSize: '7,831 molecules',
  valAUC: '73.5%',
  testAUC: '69.2%',
  latency: '~9ms',
  lastTrained: 'Dec 2024'
}

// Demo molecules with rich metadata
const DEMO_MOLECULES = [
  { name: 'Ethanol', smiles: 'CCO', icon: '🍺', category: 'Alcohol', desc: 'Common drinking alcohol - generally safe in moderation', expected: 'low' },
  { name: 'Benzene', smiles: 'c1ccccc1', icon: '⚠️', category: 'Carcinogen', desc: 'Industrial solvent - known human carcinogen', expected: 'high' },
  { name: 'Aspirin', smiles: 'CC(=O)Oc1ccccc1C(=O)O', icon: '💊', category: 'Pharmaceutical', desc: 'Common pain reliever and anti-inflammatory', expected: 'low' },
  { name: 'Caffeine', smiles: 'CN1C=NC2=C1C(=O)N(C(=O)N2C)C', icon: '☕', category: 'Stimulant', desc: 'Found in coffee - mild stimulant', expected: 'low' },
]

// Example molecules for quick testing (simplified)
const EXAMPLE_MOLECULES = [
  { name: 'Ethanol', smiles: 'CCO' },
  { name: 'Aspirin', smiles: 'CC(=O)Oc1ccccc1C(=O)O' },
  { name: 'Caffeine', smiles: 'CN1C=NC2=C1C(=O)N(C(=O)N2C)C' },
  { name: 'Benzene', smiles: 'c1ccccc1' },
  { name: 'Nicotine', smiles: 'CN1CCCC1c2cccnc2' },
]

// Load prediction history from localStorage
const loadHistory = (): PredictionHistory[] => {
  try {
    const saved = localStorage.getItem('predictionHistory')
    return saved ? JSON.parse(saved) : []
  } catch {
    return []
  }
}

// Save prediction history to localStorage
const saveHistory = (history: PredictionHistory[]) => {
  try {
    localStorage.setItem('predictionHistory', JSON.stringify(history.slice(0, 10))) // Keep last 10
  } catch {
    // Ignore storage errors
  }
}

interface DemoOverlay {
  title: string
  subtitle?: string
  icon?: string
  type: 'intro' | 'molecule' | 'typing' | 'result' | 'complete'
}

function App() {
  const [smiles, setSmiles] = useState('')
  const [result, setResult] = useState<PredictResponse | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  // New state for enhanced features
  const [showModelInfo, setShowModelInfo] = useState(false)
  const [showChart, setShowChart] = useState(true)
  const [history, setHistory] = useState<PredictionHistory[]>([])
  const [showHistory, setShowHistory] = useState(false)

  // Demo mode state
  const [demoActive, setDemoActive] = useState(false)
  const [demoOverlay, setDemoOverlay] = useState<DemoOverlay | null>(null)
  const [demoStep, setDemoStep] = useState(0)
  const [highlightElement, setHighlightElement] = useState<string | null>(null)
  const demoAbortRef = useRef(false)

  // Load history on mount
  useEffect(() => {
    setHistory(loadHistory())
  }, [])

  // Helper: delay for demo
  const delay = (ms: number) => new Promise(resolve => setTimeout(resolve, ms))

  // Helper: type text character by character
  const typeText = useCallback(async (text: string, delayMs = 60) => {
    setSmiles('')
    for (let i = 0; i < text.length; i++) {
      if (demoAbortRef.current) return
      setSmiles(text.slice(0, i + 1))
      await delay(delayMs)
    }
  }, [])

  // Prediction function (works for both manual and demo)
  const handlePredict = async (inputSmiles?: string) => {
    const smilesStr = inputSmiles || smiles
    if (!smilesStr.trim()) {
      setError('Please enter a SMILES string')
      return null
    }

    setLoading(true)
    setError(null)
    setResult(null)

    try {
      const response = await fetch('/api/predict', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ smiles: smilesStr.trim() }),
      })

      if (!response.ok) {
        throw new Error(`HTTP error: ${response.status}`)
      }

      const data: PredictResponse = await response.json()
      setResult(data)

      // Add to history if valid
      if (data.is_valid && data.predictions) {
        const toxicCount = data.predictions.filter(p => p.is_toxic).length
        const newEntry: PredictionHistory = {
          smiles: smilesStr,
          timestamp: Date.now(),
          toxicCount,
          totalEndpoints: data.predictions.length
        }
        const newHistory = [newEntry, ...history.filter(h => h.smiles !== smilesStr)].slice(0, 10)
        setHistory(newHistory)
        saveHistory(newHistory)
      }

      return data
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to get prediction')
      return null
    } finally {
      setLoading(false)
    }
  }

  const handleExampleClick = (exampleSmiles: string) => {
    setSmiles(exampleSmiles)
    setResult(null)
    setError(null)
  }

  // Demo Mode Runner
  const runDemo = useCallback(async () => {
    demoAbortRef.current = false
    setDemoActive(true)
    setResult(null)
    setError(null)
    setSmiles('')
    setDemoStep(0)
    setHighlightElement(null)

    // Intro overlay
    setDemoOverlay({
      type: 'intro',
      title: 'The Pocket Toxicologist',
      subtitle: 'Watch as AI predicts molecular toxicity in real-time',
      icon: '🧪'
    })
    await delay(3000)
    if (demoAbortRef.current) return stopDemo()

    // Loop through molecules
    for (let i = 0; i < DEMO_MOLECULES.length; i++) {
      if (demoAbortRef.current) return stopDemo()
      const mol = DEMO_MOLECULES[i]
      setDemoStep(i + 1)
      setResult(null)

      // Show molecule intro
      setDemoOverlay({
        type: 'molecule',
        title: `Testing: ${mol.name}`,
        subtitle: `${mol.category} — ${mol.desc}`,
        icon: mol.icon
      })
      await delay(2500)
      if (demoAbortRef.current) return stopDemo()

      // Highlight input and type
      setHighlightElement('input')
      setDemoOverlay({
        type: 'typing',
        title: 'Entering SMILES notation',
        subtitle: mol.smiles,
        icon: '⌨️'
      })
      await typeText(mol.smiles, 40)
      await delay(400)
      if (demoAbortRef.current) return stopDemo()

      // Highlight predict button
      setHighlightElement('button')
      setDemoOverlay({
        type: 'typing',
        title: 'Running prediction...',
        subtitle: 'GNN model analyzing structure',
        icon: '🔬'
      })
      const predResult = await handlePredict(mol.smiles)
      await delay(500)
      if (demoAbortRef.current) return stopDemo()

      // Show results - highlight results area
      setHighlightElement('results')
      const toxicCount = predResult?.predictions?.filter(p => p.is_toxic).length || 0
      setDemoOverlay({
        type: 'result',
        title: toxicCount > 3 ? 'High Toxicity Detected' : 'Low Toxicity Profile',
        subtitle: `${mol.name}: ${toxicCount}/12 endpoints flagged as toxic`,
        icon: toxicCount > 3 ? '⚠️' : '✅'
      })
      await delay(3500)
      if (demoAbortRef.current) return stopDemo()

      setHighlightElement(null)
    }

    // Complete
    setHighlightElement(null)
    setDemoOverlay({
      type: 'complete',
      title: 'Demo Complete!',
      subtitle: 'Try it yourself — enter any SMILES string',
      icon: '🎉'
    })
    await delay(3500)
    stopDemo()
  }, [typeText])

  const stopDemo = () => {
    demoAbortRef.current = true
    setDemoActive(false)
    setDemoOverlay(null)
    setDemoStep(0)
    setHighlightElement(null)
  }

  return (
    <div className="app">
      {/* Demo Mode - Floating Narrator Card (doesn't block the app) */}
      {demoOverlay && (
        <>
          {/* Subtle backdrop - doesn't block interaction */}
          <div className="demo-subtle-backdrop" />

          {/* Narrator Card - Side panel style */}
          <div className={`narrator-card type-${demoOverlay.type}`}>
            <div className="narrator-header">
              {demoOverlay.icon && <span className="narrator-icon">{demoOverlay.icon}</span>}
              <div className="narrator-content">
                <h3 className="narrator-title">{demoOverlay.title}</h3>
                {demoOverlay.subtitle && (
                  <p className="narrator-subtitle">
                    {demoOverlay.type === 'typing' ? (
                      <code>{demoOverlay.subtitle}</code>
                    ) : (
                      demoOverlay.subtitle
                    )}
                  </p>
                )}
              </div>
            </div>
            {demoActive && demoStep > 0 && (
              <div className="narrator-footer">
                <span className="narrator-step">Step {demoStep} of {DEMO_MOLECULES.length}</span>
                <button className="narrator-skip-btn" onClick={stopDemo}>Skip Demo</button>
              </div>
            )}
          </div>
        </>
      )}

      <header className="header">
        <div className="header-content">
          <h1>🧪 The Pocket Toxicologist</h1>
          <p className="subtitle">Molecular Toxicity Prediction using Graph Neural Networks</p>
        </div>
        <div className="header-actions">
          <button
            className="info-btn"
            onClick={() => setShowModelInfo(!showModelInfo)}
            title="Model Information"
          >
            ℹ️ Model
          </button>
          <button
            className="history-btn"
            onClick={() => setShowHistory(!showHistory)}
            title="Prediction History"
            disabled={history.length === 0}
          >
            📜 History {history.length > 0 && `(${history.length})`}
          </button>
          <button
            className={`demo-btn ${demoActive ? 'demo-btn-active' : ''}`}
            onClick={demoActive ? stopDemo : runDemo}
            disabled={loading}
          >
            {demoActive ? '⏹ Stop' : '▶ Demo'}
          </button>
        </div>
      </header>

      {/* Model Info Panel */}
      {showModelInfo && (
        <section className="model-info-panel">
          <div className="model-info-header">
            <h3>🤖 Model Information</h3>
            <button className="close-btn" onClick={() => setShowModelInfo(false)}>×</button>
          </div>
          <div className="model-info-grid">
            <div className="info-item">
              <span className="info-label">Architecture</span>
              <span className="info-value">{MODEL_INFO.architecture}</span>
            </div>
            <div className="info-item">
              <span className="info-label">Dataset</span>
              <span className="info-value">{MODEL_INFO.dataset}</span>
            </div>
            <div className="info-item">
              <span className="info-label">Training Size</span>
              <span className="info-value">{MODEL_INFO.trainSize}</span>
            </div>
            <div className="info-item">
              <span className="info-label">Validation AUC</span>
              <span className="info-value highlight">{MODEL_INFO.valAUC}</span>
            </div>
            <div className="info-item">
              <span className="info-label">Test AUC</span>
              <span className="info-value">{MODEL_INFO.testAUC}</span>
            </div>
            <div className="info-item">
              <span className="info-label">Avg Latency</span>
              <span className="info-value">{MODEL_INFO.latency}</span>
            </div>
          </div>
        </section>
      )}

      {/* Prediction History Panel */}
      {showHistory && history.length > 0 && (
        <section className="history-panel">
          <div className="history-header">
            <h3>📜 Recent Predictions</h3>
            <button className="close-btn" onClick={() => setShowHistory(false)}>×</button>
          </div>
          <div className="history-list">
            {history.map((item, idx) => (
              <button
                key={idx}
                className="history-item"
                onClick={() => {
                  setSmiles(item.smiles)
                  setShowHistory(false)
                  handlePredict(item.smiles)
                }}
              >
                <code className="history-smiles">{item.smiles}</code>
                <span className={`history-result ${item.toxicCount > 3 ? 'toxic' : 'safe'}`}>
                  {item.toxicCount}/{item.totalEndpoints} toxic
                </span>
              </button>
            ))}
          </div>
          <button className="clear-history-btn" onClick={() => { setHistory([]); saveHistory([]) }}>
            Clear History
          </button>
        </section>
      )}

      <main className="main">
        <section className="input-section">
          <label htmlFor="smiles-input">Enter SMILES:</label>
          <div className="input-row">
            <input
              id="smiles-input"
              type="text"
              value={smiles}
              onChange={(e) => setSmiles(e.target.value)}
              placeholder="e.g., CCO (ethanol)"
              onKeyDown={(e) => e.key === 'Enter' && handlePredict()}
              disabled={demoActive}
              className={highlightElement === 'input' ? 'demo-highlight' : ''}
            />
            <button
              onClick={() => handlePredict()}
              disabled={loading || demoActive}
              className={highlightElement === 'button' ? 'demo-highlight' : ''}
            >
              {loading ? 'Predicting...' : 'Predict'}
            </button>
          </div>

          <div className="examples">
            <span>Try: </span>
            {EXAMPLE_MOLECULES.map((mol) => (
              <button
                key={mol.smiles}
                className="example-btn"
                onClick={() => handleExampleClick(mol.smiles)}
                disabled={demoActive}
              >
                {mol.name}
              </button>
            ))}
          </div>
        </section>

        {error && <div className="error">{error}</div>}

        {result && (
          <section className={`results-section ${highlightElement === 'results' ? 'demo-highlight' : ''}`}>
            <div className="results-header">
              <h2>Results for <code>{result.smiles}</code></h2>
              <div className="results-controls">
                <button
                  className={`view-toggle ${showChart ? 'active' : ''}`}
                  onClick={() => setShowChart(true)}
                  title="Chart View"
                >
                  📊
                </button>
                <button
                  className={`view-toggle ${!showChart ? 'active' : ''}`}
                  onClick={() => setShowChart(false)}
                  title="Grid View"
                >
                  ▦
                </button>
                <span className="latency">⚡ {result.latency_ms.toFixed(1)}ms</span>
              </div>
            </div>

            {/* Summary Banner */}
            {result.is_valid && result.predictions && (
              <div className={`results-summary ${result.predictions.filter(p => p.is_toxic).length > 3 ? 'high-risk' : 'low-risk'}`}>
                <span className="summary-icon">
                  {result.predictions.filter(p => p.is_toxic).length > 3 ? '⚠️' : '✅'}
                </span>
                <span className="summary-text">
                  {result.predictions.filter(p => p.is_toxic).length > 3
                    ? `High Risk: ${result.predictions.filter(p => p.is_toxic).length}/12 endpoints flagged`
                    : `Low Risk: ${result.predictions.filter(p => p.is_toxic).length}/12 endpoints flagged`}
                </span>
              </div>
            )}

            {!result.is_valid ? (
              <div className="error">{result.error}</div>
            ) : showChart && result.predictions ? (
              /* Chart View */
              <div className="chart-container">
                <ResponsiveContainer width="100%" height={300}>
                  <BarChart
                    data={result.predictions.map(p => ({
                      name: p.task.replace('NR-', '').replace('SR-', ''),
                      probability: Math.round(p.probability * 100),
                      isToxic: p.is_toxic,
                      fullName: p.task
                    }))}
                    layout="vertical"
                    margin={{ top: 5, right: 30, left: 60, bottom: 5 }}
                  >
                    <XAxis type="number" domain={[0, 100]} tickFormatter={(v) => `${v}%`} />
                    <YAxis type="category" dataKey="name" width={50} tick={{ fontSize: 11 }} />
                    <Tooltip
                      formatter={(value: number) => [`${value}%`, 'Toxicity Probability']}
                      labelFormatter={(label) => result.predictions?.find(p => p.task.includes(label))?.task || label}
                      contentStyle={{ background: '#1e293b', border: '1px solid #334155', borderRadius: '8px' }}
                    />
                    <ReferenceLine x={50} stroke="#f59e0b" strokeDasharray="3 3" label={{ value: 'Threshold', fill: '#f59e0b', fontSize: 10 }} />
                    <Bar dataKey="probability" radius={[0, 4, 4, 0]}>
                      {result.predictions.map((entry, index) => (
                        <Cell key={`cell-${index}`} fill={entry.is_toxic ? '#ef4444' : '#10b981'} />
                      ))}
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
              </div>
            ) : (
              /* Grid View */
              <div className="predictions">
                {result.predictions?.map((pred) => (
                  <div
                    key={pred.task}
                    className={`prediction-card ${pred.is_toxic ? 'toxic' : 'safe'}`}
                  >
                    <div className="task-name">{pred.task}</div>
                    <div className="probability">
                      {(pred.probability * 100).toFixed(1)}%
                    </div>
                    <div className="status">
                      {pred.is_toxic ? '⚠️ Toxic' : '✓ Safe'}
                    </div>
                  </div>
                ))}
              </div>
            )}
          </section>
        )}
      </main>

      <footer className="footer">
        <p>Powered by GCN • Tox21 Dataset • 12 Toxicity Endpoints</p>
      </footer>
    </div>
  )
}

export default App
