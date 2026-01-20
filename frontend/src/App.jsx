import { useState, useEffect } from 'react'
import axios from 'axios'
import ReactMarkdown from 'react-markdown'
import './App.css'

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

// 多語言翻譯
const translations = {
  zh: {
    title: '台灣元成機械',
    subtitle: '設備選型智慧查詢系統',
    tabChat: '自然語言查詢',
    tabSC: 'SC 可換膜衣鍋',
    tabSpecs: '規格總覽',
    welcome: '歡迎使用設備選型查詢',
    welcomeDesc: '您可以用自然語言詢問設備相關問題，例如：',
    allTypes: '全部機型',
    smgName: 'SMG 超級混合造粒機',
    fbdName: 'FBD 流動床乾燥機',
    scName: 'SC 包衣機',
    inputPlaceholder: '請輸入您的問題...',
    submit: '送出',
    loading: '查詢中...',
    queryFailed: '查詢失敗，請稍後再試。',
    scTitle: 'SC 包衣機 - 可換膜衣鍋方案查詢',
    scDesc: 'SC 包衣機支援「可換膜衣鍋」功能，客戶可以購買一台機器，搭配最多 3 個不同尺寸的膜衣鍋，以滿足不同產量需求。請輸入您的產量範圍，系統將為您推薦最佳組合。',
    minWeight: '最小產量 (Kg/Batch)',
    maxWeight: '最大產量 (Kg/Batch)',
    queryBtn: '查詢推薦組合',
    recommendation: '推薦方案',
    queryRange: '查詢範圍',
    actualCoverage: '實際覆蓋',
    model: '型號',
    panDiameter: '鍋徑 (cm)',
    minWeightCol: '最小重量 (Kg)',
    maxWeightCol: '最大重量 (Kg)',
    specsTitle: '設備規格總覽',
    densityBasis: '計算基準：比重',
    minVolume: '最小容積 (L)',
    maxVolume: '最大容積 (L)',
    footer: '© 台灣元成機械 - 設備選型智慧查詢系統',
    exampleQueries: [
      '我需要做 50 公斤的錠劑，推薦哪個機型？',
      '產量範圍 100-300 公斤，適合哪個 SC 型號？',
      'SMG-100 可以處理多少公斤？',
      'FBD 有哪些型號？',
      '包衣機最大可以做多少？'
    ],
    egPlaceholder: '例如: ',
    newChat: '開啟新對話'
  },
  en: {
    title: 'Yenchen Machinery Co. Ltd',
    subtitle: 'Equipment Selection System',
    tabChat: 'Natural Language Query',
    tabSC: 'SC Interchangeable Pan',
    tabSpecs: 'Specifications',
    welcome: 'Welcome to Equipment Selection',
    welcomeDesc: 'You can ask equipment-related questions in natural language, for example:',
    allTypes: 'All Types',
    smgName: 'SMG Super Mixer Granulator',
    fbdName: 'FBD Fluidized Bed Dryer',
    scName: 'SC Sugar/Film Coater',
    inputPlaceholder: 'Enter your question...',
    submit: 'Submit',
    loading: 'Loading...',
    queryFailed: 'Query failed, please try again.',
    scTitle: 'SC Coater - Interchangeable Pan Query',
    scDesc: 'SC Coater supports interchangeable pan function. Customers can purchase one machine with up to 3 different pan sizes to meet various production needs. Enter your production range and the system will recommend the best combination.',
    minWeight: 'Min Weight (Kg/Batch)',
    maxWeight: 'Max Weight (Kg/Batch)',
    queryBtn: 'Query Recommendation',
    recommendation: 'Recommendation',
    queryRange: 'Query Range',
    actualCoverage: 'Actual Coverage',
    model: 'Model',
    panDiameter: 'Pan Diameter (cm)',
    minWeightCol: 'Min Weight (Kg)',
    maxWeightCol: 'Max Weight (Kg)',
    specsTitle: 'Equipment Specifications',
    densityBasis: 'Calculation basis: Density',
    minVolume: 'Min Volume (L)',
    maxVolume: 'Max Volume (L)',
    footer: '© Yenchen Machinery Co. Ltd - Equipment Selection System',
    exampleQueries: [
      'I need to process 50 kg tablets, which model do you recommend?',
      'Production range 100-300 kg, which SC model is suitable?',
      'How many kg can SMG-100 handle?',
      'What FBD models are available?',
      'What is the maximum capacity of the coater?'
    ],
    egPlaceholder: 'e.g.: ',
    newChat: 'New Chat'
  }
}

function App() {
  const [lang, setLang] = useState('zh')
  const [query, setQuery] = useState('')
  const [response, setResponse] = useState('')
  const [loading, setLoading] = useState(false)
  const [equipmentData, setEquipmentData] = useState(null)
  const [selectedType, setSelectedType] = useState('')
  const [activeTab, setActiveTab] = useState('chat')
  const [chatHistory, setChatHistory] = useState([])

  // SC 可換膜衣鍋查詢
  const [scMinWeight, setScMinWeight] = useState('')
  const [scMaxWeight, setScMaxWeight] = useState('')
  const [scResult, setScResult] = useState(null)

  const t = translations[lang]

  useEffect(() => {
    fetchEquipmentData()
  }, [])

  const fetchEquipmentData = async () => {
    try {
      const res = await axios.get(`${API_BASE_URL}/api/equipment`)
      setEquipmentData(res.data)
    } catch (error) {
      console.error('Failed to load equipment data:', error)
    }
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    if (!query.trim()) return

    setLoading(true)
    const userMessage = { role: 'user', content: query }
    setChatHistory(prev => [...prev, userMessage])

    try {
      const res = await axios.post(`${API_BASE_URL}/api/query`, {
        query: query,
        equipment_type: selectedType || null,
        language: lang
      })

      const assistantMessage = { role: 'assistant', content: res.data.response }
      setChatHistory(prev => [...prev, assistantMessage])
      setResponse(res.data.response)
    } catch (error) {
      const errorMessage = { role: 'assistant', content: t.queryFailed }
      setChatHistory(prev => [...prev, errorMessage])
    } finally {
      setLoading(false)
      setQuery('')
    }
  }

  const handleScQuery = async () => {
    if (!scMinWeight || !scMaxWeight) return

    setLoading(true)
    try {
      const res = await axios.get(`${API_BASE_URL}/api/sc/interchangeable`, {
        params: {
          min_weight: parseFloat(scMinWeight),
          max_weight: parseFloat(scMaxWeight),
          language: lang
        }
      })
      setScResult(res.data)
    } catch (error) {
      setScResult({ success: false, message: t.queryFailed })
    } finally {
      setLoading(false)
    }
  }

  const toggleLang = () => {
    setLang(lang === 'zh' ? 'en' : 'zh')
  }

  return (
    <div className="app">
      <header className="header">
        <div className="lang-switch">
          <button onClick={toggleLang} className="lang-btn">
            {lang === 'zh' ? 'EN' : '中文'}
          </button>
        </div>
        <h1>{t.title}</h1>
        <p className="subtitle">{t.subtitle}</p>
      </header>

      <nav className="tabs">
        <button
          className={activeTab === 'chat' ? 'active' : ''}
          onClick={() => setActiveTab('chat')}
        >
          {t.tabChat}
        </button>
        <button
          className={activeTab === 'sc' ? 'active' : ''}
          onClick={() => setActiveTab('sc')}
        >
          {t.tabSC}
        </button>
        <button
          className={activeTab === 'specs' ? 'active' : ''}
          onClick={() => setActiveTab('specs')}
        >
          {t.tabSpecs}
        </button>
      </nav>

      <main className="main">
        {activeTab === 'chat' && (
          <div className="chat-container">
            {chatHistory.length > 0 && (
              <div className="chat-header">
                <button className="new-chat-btn" onClick={() => setChatHistory([])}>
                  {t.newChat}
                </button>
              </div>
            )}
            <div className="chat-messages">
              {chatHistory.length === 0 && (
                <div className="welcome">
                  <h2>{t.welcome}</h2>
                  <p>{t.welcomeDesc}</p>
                  <div className="example-queries">
                    {t.exampleQueries.map((q, i) => (
                      <button
                        key={i}
                        className="example-btn"
                        onClick={() => setQuery(q)}
                      >
                        {q}
                      </button>
                    ))}
                  </div>
                </div>
              )}
              {chatHistory.map((msg, i) => (
                <div key={i} className={`message ${msg.role}`}>
                  <div className="message-content">
                    {msg.role === 'assistant' ? (
                      <ReactMarkdown>{msg.content}</ReactMarkdown>
                    ) : (
                      msg.content
                    )}
                  </div>
                </div>
              ))}
              {loading && (
                <div className="message assistant">
                  <div className="message-content loading">
                    <span className="dot"></span>
                    <span className="dot"></span>
                    <span className="dot"></span>
                  </div>
                </div>
              )}
            </div>

            <form onSubmit={handleSubmit} className="chat-input">
              <select
                value={selectedType}
                onChange={(e) => setSelectedType(e.target.value)}
                className="type-select"
              >
                <option value="">{t.allTypes}</option>
                <option value="SMG">{t.smgName}</option>
                <option value="FBD">{t.fbdName}</option>
                <option value="SC">{t.scName}</option>
              </select>
              <input
                type="text"
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder={t.inputPlaceholder}
                disabled={loading}
              />
              <button type="submit" disabled={loading || !query.trim()}>
                {loading ? t.loading : t.submit}
              </button>
            </form>
          </div>
        )}

        {activeTab === 'sc' && (
          <div className="sc-container">
            <h2>{t.scTitle}</h2>
            <p className="sc-description">{t.scDesc}</p>

            <div className="sc-form">
              <div className="input-group">
                <label>{t.minWeight}</label>
                <input
                  type="number"
                  value={scMinWeight}
                  onChange={(e) => setScMinWeight(e.target.value)}
                  placeholder={t.egPlaceholder + "10"}
                />
              </div>
              <div className="input-group">
                <label>{t.maxWeight}</label>
                <input
                  type="number"
                  value={scMaxWeight}
                  onChange={(e) => setScMaxWeight(e.target.value)}
                  placeholder={t.egPlaceholder + "100"}
                />
              </div>
              <button onClick={handleScQuery} disabled={loading || !scMinWeight || !scMaxWeight}>
                {t.queryBtn}
              </button>
            </div>

            {scResult && (
              <div className={`sc-result ${scResult.success ? 'success' : 'error'}`}>
                {scResult.success ? (
                  <>
                    <h3>{t.recommendation}</h3>
                    <p className="recommendation">{scResult.recommendation}</p>
                    <div className="coverage-info">
                      <p>{t.queryRange}: {scResult.query_range.min} - {scResult.query_range.max} Kg</p>
                      <p>{t.actualCoverage}: {scResult.actual_coverage.min} - {scResult.actual_coverage.max} Kg</p>
                    </div>
                    <table className="result-table">
                      <thead>
                        <tr>
                          <th>{t.model}</th>
                          <th>{t.panDiameter}</th>
                          <th>{t.minWeightCol}</th>
                          <th>{t.maxWeightCol}</th>
                        </tr>
                      </thead>
                      <tbody>
                        {scResult.combination.map((model, i) => (
                          <tr key={i}>
                            <td>{model.model}</td>
                            <td>{model.pan_diameter}</td>
                            <td>{model.min_weight}</td>
                            <td>{model.max_weight}</td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </>
                ) : (
                  <p className="error-message">{scResult.message}</p>
                )}
              </div>
            )}
          </div>
        )}

        {activeTab === 'specs' && equipmentData && (
          <div className="specs-container">
            <h2>{t.specsTitle}</h2>

            {Object.entries(equipmentData.equipment_types).map(([type, data]) => (
              <div key={type} className="equipment-section">
                <h3>{type} - {lang === 'zh' ? data.full_name : data.english_name}</h3>
                <p className="equipment-desc">{data.description}</p>
                <p className="density-info">
                  {t.densityBasis} {data.density_basis} {data.density_unit}
                </p>

                <table className="specs-table">
                  <thead>
                    <tr>
                      <th>{t.model}</th>
                      <th>{t.minVolume}</th>
                      <th>{t.maxVolume}</th>
                      <th>{t.minWeightCol}</th>
                      <th>{t.maxWeightCol}</th>
                      {type === 'SC' && <th>{t.panDiameter}</th>}
                    </tr>
                  </thead>
                  <tbody>
                    {data.models.map((model, i) => (
                      <tr key={i}>
                        <td>{model.model}</td>
                        <td>{model.min_volume}</td>
                        <td>{model.max_volume}</td>
                        <td>{model.min_weight}</td>
                        <td>{model.max_weight}</td>
                        {type === 'SC' && <td>{model.pan_diameter}</td>}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            ))}
          </div>
        )}
      </main>

      <footer className="footer">
        <p>{t.footer}</p>
      </footer>
    </div>
  )
}

export default App
