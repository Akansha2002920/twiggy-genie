
import { useEffect, useRef, useState } from 'react'
import {
  ArrowUp,
  Bot,
  Check,
  ChefHat,
  Clock3,
  Leaf,
  MapPin,
  MessageCircle,
  Plus,
  Send,
  ShoppingBag,
  ShoppingCart,
  Sparkles,
  User,
  Utensils,
  Wallet,
  X,
} from 'lucide-react'
import './App.css'
import AuthScreen from './components/Auth/AuthScreen'

const BACKEND_URL = import.meta.env.VITE_BACKEND_URL || 'http://127.0.0.1:8000'
const AGENT_URL = import.meta.env.VITE_AGENT_URL || 'http://127.0.0.1:8002'

type Message = {

  id: number
  role: 'assistant' | 'user'
  content: string
}

type Diet = 'veg' | 'nonveg' | 'jain' | 'eggetarian'

type CartSummary = {
  cart_id: string | null
  restaurant_id: string | null
  restaurant_name: string | null
  items: Array<{
    id: string
    dish_id: string
    dish_name: string
    veg_type: string
    quantity: number
    unit_price: number
    total_price: number
    allergens: string[] | null
  }>
  item_count: number
  subtotal: number
  delivery_fee: number
  total_amount: number
}

const suggestions = [
  { icon: '🥗', text: 'Find vegetarian restaurants near me' },
  { icon: '🍕', text: 'Suggest something delicious under ₹300' },
  { icon: '🌶️', text: 'Show me spicy food options' },
  { icon: '🍱', text: 'Find Jain-friendly meals' },
]

function App() {
  const [diet, setDiet] = useState<Diet>('veg')
  const [city, setCity] = useState('Delhi')
  const [budget, setBudget] = useState('500')
  const [allergens, setAllergens] = useState<string[]>([])
  const [token, setToken] = useState('')
  const [authenticated, setAuthenticated] = useState(false)
const [authReady, setAuthReady] = useState(false)
const [userName, setUserName] = useState('Food explorer')
  const [conversationId, setConversationId] = useState('')
  const [messages, setMessages] = useState<Message[]>([
    {
      id: 1,
      role: 'assistant',
      content:
        "Hey there! I'm Twiggy Genie, your personal food ordering assistant. 🍊\n\nTell me what you're craving, and I'll find the perfect restaurants and dishes for you. I'll also make sure your dietary preferences are respected!",
    },
  ])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [tokenLoading, setTokenLoading] = useState(true)
  const [error, setError] = useState('')
  const [cartOpen, setCartOpen] = useState(false)
  const [cart, setCart] = useState<CartSummary | null>(null)
  const [cartLoading, setCartLoading] = useState(false)

  const messagesEndRef = useRef<HTMLDivElement>(null)
  const inputRef = useRef<HTMLTextAreaElement>(null)

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, loading])


  useEffect(() => {
  async function restoreSession() {
    const savedToken = localStorage.getItem('twiggy_token')

    if (!savedToken) {
      setAuthReady(true)
      setTokenLoading(false)
      return
    }

    try {
      const response = await fetch(`${BACKEND_URL}/api/auth/me`, {
        headers: {
          Authorization: `Bearer ${savedToken}`,
        },
      })

      if (!response.ok) {
        throw new Error('Session expired')
      }

      const profile = await response.json()

      setToken(savedToken)
      setUserName(profile.full_name || 'Food explorer')
      setDiet(profile.diet || 'veg')
      setCity(profile.city || 'Delhi')
      setBudget(String(profile.default_budget || 500))
      setAllergens(profile.allergens || [])
      setAuthenticated(true)
    } catch {
      localStorage.removeItem('twiggy_token')
      setToken('')
    } finally {
      setAuthReady(true)
      setTokenLoading(false)
    }
  }

  restoreSession()
}, [])

  async function updatePreferences() {
  setTokenLoading(true)
  setError('')

  try {
    const response = await fetch(`${BACKEND_URL}/api/auth/me`, {
      method: 'PATCH',
      headers: {
        'Content-Type': 'application/json',
        Authorization: `Bearer ${token}`,
      },
      body: JSON.stringify({
        diet,
        city,
        default_budget: Number(budget) || 500,
        allergens,
      }),
    })

    const data = await response.json()

    if (!response.ok) {
      throw new Error(data.detail || 'Unable to update preferences.')
    }

    setConversationId('')
    setMessages([
      {
        id: Date.now(),
        role: 'assistant',
        content: 'Your preferences have been saved! Let me find something delicious for you.',
      },
    ])
    setCart(null)
  } catch (err) {
    setError(err instanceof Error ? err.message : 'Unable to save preferences.')
  } finally {
    setTokenLoading(false)
  }
}

  async function handleAuthSuccess(accessToken: string, authData: any) {
  localStorage.setItem('twiggy_token', accessToken)
  setToken(accessToken)

  try {
    const response = await fetch(`${BACKEND_URL}/api/auth/me`, {
      headers: {
        Authorization: `Bearer ${accessToken}`,
      },
    })

    if (!response.ok) {
      throw new Error('Unable to load your profile.')
    }

    const profile = await response.json()

    setUserName(profile.full_name || authData.full_name || 'Food explorer')
    setDiet(profile.diet || 'veg')
    setCity(profile.city || 'Delhi')
    setBudget(String(profile.default_budget || 500))
    setAllergens(profile.allergens || [])
  } catch (err) {
    setError(err instanceof Error ? err.message : 'Profile loading failed.')
  }

  setConversationId('')
  setCart(null)
  setAuthenticated(true)
  setMessages([
    {
      id: Date.now(),
      role: 'assistant',
      content: "Welcome to Twiggy Genie! What are you craving today?",
    },
  ])
}

function logout() {
  localStorage.removeItem('twiggy_token')
  setToken('')
  setAuthenticated(false)
  setUserName('Food explorer')
  setConversationId('')
  setCart(null)
  setCartOpen(false)
  setInput('')
  setError('')
}

  async function sendMessage(text?: string) {
    const message = (text ?? input).trim()
    if (!message || loading || !token) return

    setInput('')
    setError('')
    setMessages((previous) => [
      ...previous,
      { id: Date.now(), role: 'user', content: message },
    ])
    setLoading(true)

    try {
      const response = await fetch(`${AGENT_URL}/chat`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({
          message,
          ...(conversationId ? { conversation_id: conversationId } : {}),
        }),
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'The assistant could not process your message.')
      }

      if (data.conversation_id) {
        setConversationId(data.conversation_id)
      }

      setMessages((previous) => [
        ...previous,
        {
          id: Date.now() + 1,
          role: 'assistant',
          content: data.response || 'I am here to help. What would you like to eat?',
        },
      ])

      if (/\bcart\b|\badded\b|\border\b|\bpreview\b/i.test(message)) {
        await loadCart()
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Something went wrong.')
      setMessages((previous) => [
        ...previous,
        {
          id: Date.now() + 1,
          role: 'assistant',
          content: 'I ran into a connection issue. Please try sending your message again.',
        },
      ])
    } finally {
      setLoading(false)
    }
  }

  async function loadCart() {
  if (!token) return

  setCartLoading(true)

  try {
    const response = await fetch(`${BACKEND_URL}/api/cart/`, {
      headers: {
        Authorization: `Bearer ${token}`,
      },
    })

    const data = await response.json()

    if (!response.ok) {
      throw new Error(data.detail || 'Unable to load cart')
    }

    setCart(data)
  } catch (err) {
    setError(
      err instanceof Error ? err.message : 'Unable to load cart'
    )
  } finally {
    setCartLoading(false)
  }
}
useEffect(() => {
  if (authenticated && token) {
    loadCart()
  }
}, [authenticated, token])

async function updateCartQuantity(itemId: string, quantity: number) {
  if (!token) return

  try {
    const response = quantity <= 0
      ? await fetch(`${BACKEND_URL}/api/cart/items/${itemId}`, {
          method: 'DELETE',
          headers: {
            Authorization: `Bearer ${token}`,
          },
        })
      : await fetch(`${BACKEND_URL}/api/cart/items/${itemId}`, {
          method: 'PATCH',
          headers: {
            'Content-Type': 'application/json',
            Authorization: `Bearer ${token}`,
          },
          body: JSON.stringify({ quantity }),
        })

    const data = await response.json()

    if (!response.ok) {
      throw new Error(data.detail || 'Unable to update cart')
    }

    await loadCart()
  } catch (err) {
    setError(err instanceof Error ? err.message : 'Unable to update cart')
  }
}

  function toggleAllergen(value: string) {
    setAllergens((previous) =>
      previous.includes(value)
        ? previous.filter((item) => item !== value)
        : [...previous, value],
    )
  }

  function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault()
    sendMessage()
  }

  if (!authReady) {
  return (
    <div className="auth-loading">
      <ChefHat size={35} />
      <p>Preparing your Twiggy Genie experience...</p>
    </div>
  )
}

if (!authenticated) {
  return <AuthScreen onSuccess={handleAuthSuccess} />
}

return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon"><ChefHat size={25} /></div>
          <div>
            <h1>Twiggy<span>Genie</span></h1>
            <small>YOUR FOOD COMPANION</small>
          </div>
        </div>

        <button className="new-chat" onClick={() => {
          setConversationId('')
          setMessages([{
            id: Date.now(),
            role: 'assistant',
            content: 'A fresh start! What are you craving today? 🍊',
          }])
        }}>
          <Plus size={18} /> New conversation
        </button>

        <div className="sidebar-section">
          <p className="section-label">YOUR SPACE</p>
          <div className="nav-item active"><MessageCircle size={18} /> AI Food Assistant</div>
          <button className="nav-item" onClick={() => setCartOpen(true)}>
            <ShoppingBag size={18} /> Your cart
          </button>
        </div>

        <div className="preferences">
          <div className="preferences-heading">
            <span className="section-label">FOOD PREFERENCES</span>
            <Leaf size={17} color="#399765" />
          </div>

          <label className="field-label">Dietary preference</label>
          <select value={diet} onChange={(e) => setDiet(e.target.value as Diet)}>
            <option value="veg">Vegetarian</option>
            <option value="nonveg">Non-vegetarian</option>
            <option value="jain">Jain</option>
            <option value="eggetarian">Eggetarian</option>
          </select>

          <label className="field-label">Your city</label>
          <select value={city} onChange={(e) => setCity(e.target.value)}>
            {['Delhi', 'Mumbai', 'Bengaluru', 'Hyderabad', 'Chennai', 'Kolkata'].map((item) => (
              <option key={item} value={item}>{item}</option>
            ))}
          </select>

          <label className="field-label">Budget per order (₹)</label>
          <input
            type="number"
            min="1"
            value={budget}
            onChange={(e) => setBudget(e.target.value)}
          />

          <label className="field-label">Allergens to avoid</label>
          <div className="allergen-list">
            {['dairy', 'gluten', 'peanut', 'egg', 'soy', 'shellfish', 'tree_nut'].map((item) => (
              <button
                key={item}
                className={`allergen-chip ${allergens.includes(item) ? 'selected' : ''}`}
                onClick={() => toggleAllergen(item)}
                type="button"
              >
                {allergens.includes(item) && <Check size={12} />}
                {item.replace('_', ' ')}
              </button>
            ))}
          </div>

          <button
            className="save-preferences"
            onClick={updatePreferences}
            disabled={tokenLoading}
          >
            {tokenLoading ? 'Connecting...' : 'Save preferences'}
          </button>
        </div>

        <div className="sidebar-footer">
  <div className="avatar"><User size={18} /></div>
  <div>
    <strong>{userName}</strong>
    <small>Ready to discover</small>
  </div>
  <button className="logout-button" onClick={logout} title="Sign out">
    Sign out
  </button>
</div>
      </aside>

      <main className="main-area">
        <header className="topbar">
          <div className="breadcrumb">Your space <span>/</span> AI Food Assistant</div>
          <div className="topbar-actions">
            <span className="connection-status">
              <span className={`status-dot ${token ? 'online' : ''}`} />
              {token ? 'Connected' : 'Connecting'}
            </span>
            <button className="cart-button" onClick={() => setCartOpen(!cartOpen)}>
              <ShoppingCart size={19} /> Cart
            </button>
          </div>
        </header>

        <section className="chat-layout">
          <div className="chat-content">
            <div className="welcome-heading">
              <div className="welcome-tag"><Sparkles size={14} /> YOUR PERSONAL FOOD ASSISTANT</div>
              <h2>What's cooking <span>today?</span></h2>
              <p>Tell me what you're craving. I'll take care of the rest.</p>
            </div>

            <div className="chat-messages">
              {messages.map((message) => (
                <div className={`message-row ${message.role}`} key={message.id}>
                  {message.role === 'assistant' && (
                    <div className="message-avatar"><Bot size={19} /></div>
                  )}
                  <div className="message-bubble">
                    <div className="message-author">
                      {message.role === 'assistant' ? 'Twiggy Genie' : 'You'}
                    </div>
                    <div className="message-text">
                      {message.content.split('\n').map((line, index) => (
                        <span key={index}>
                          {line || '\u00a0'}
                          <br />
                        </span>
                      ))}
                    </div>
                  </div>
                  {message.role === 'user' && (
                    <div className="user-avatar"><User size={17} /></div>
                  )}
                </div>
              ))}

              {loading && (
                <div className="message-row assistant">
                  <div className="message-avatar"><Bot size={19} /></div>
                  <div className="message-bubble typing-bubble">
                    <div className="message-author">Twiggy Genie</div>
                    <div className="typing-indicator"><span /><span /><span /></div>
                  </div>
                </div>
              )}
              <div ref={messagesEndRef} />
            </div>

            {messages.length === 1 && (
              <div className="suggestion-area">
                <p>NOT SURE WHAT TO ASK? TRY ONE OF THESE</p>
                <div className="suggestion-grid">
                  {suggestions.map((item) => (
                    <button
                      key={item.text}
                      className="suggestion-card"
                      onClick={() => sendMessage(item.text)}
                      disabled={!token || loading}
                    >
                      <span>{item.icon}</span>{item.text}<ArrowUp size={15} />
                    </button>
                  ))}
                </div>
              </div>
            )}

            {error && <div className="error-message">{error}</div>}

            <form className="chat-composer" onSubmit={handleSubmit}>
              <textarea
                ref={inputRef}
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onKeyDown={(e) => {
                  if (e.key === 'Enter' && !e.shiftKey) {
                    e.preventDefault()
                    sendMessage()
                  }
                }}
                placeholder={tokenLoading ? 'Connecting to Twiggy Genie...' : 'Ask me anything about food...'}
                disabled={!token || loading}
                rows={1}
              />
              <button
                type="submit"
                disabled={!input.trim() || !token || loading}
                aria-label="Send message"
              >
                <Send size={19} />
              </button>
            </form>
            <div className="composer-note">
              <Sparkles size={13} /> Powered by Gemini AI · Your preferences are respected
            </div>
          </div>

          <aside className="right-panel">
            <div className="panel-card">
              <div className="panel-title"><Utensils size={18} /> Your food profile</div>
              <div className="profile-item"><Leaf size={16} /> <span>Diet</span><strong>{diet}</strong></div>
              <div className="profile-item"><MapPin size={16} /> <span>Location</span><strong>{city}</strong></div>
              <div className="profile-item"><Wallet size={16} /> <span>Budget</span><strong>₹{budget || '0'}</strong></div>
              <div className="profile-item"><Clock3 size={16} /> <span>Session</span><strong>{token ? 'Active' : 'Pending'}</strong></div>
            </div>

            <div className="panel-card discover-card">
              <div className="discover-icon">🍜</div>
              <h3>Good food, good mood.</h3>
              <p>Discover delicious meals picked around your taste, budget and dietary needs.</p>
              <div className="discover-decoration"><ChefHat size={35} /></div>
            </div>

            <div className="panel-card safety-card">
              <div className="safety-heading"><Check size={16} /> Your safety matters</div>
              <p>Dietary restrictions and allergen preferences are checked by our ordering system.</p>
            </div>
          </aside>
        </section>
      </main>

      {cartOpen && (
        <div className="drawer-backdrop" onClick={() => setCartOpen(false)}>
          <aside className="cart-drawer" onClick={(e) => e.stopPropagation()}>
            <div className="drawer-heading">
              <div><ShoppingBag size={20} /><h2>Your cart</h2></div>
              <button onClick={() => setCartOpen(false)} aria-label="Close cart"><X size={20} /></button>
            </div>
            {cartLoading ? (
              <p>Loading your cart...</p>
            ) : cart?.items?.length ? (
              <div>
                {cart.items.map((item) => (
  <div key={item.id} className="cart-line">
    <div className="cart-item-info">
      <span className="cart-item-name">{item.dish_name}</span>

      <div className="quantity-controls">
        <button
          onClick={() => updateCartQuantity(item.id, item.quantity - 1)}
          aria-label="Decrease quantity"
          disabled={cartLoading}
        >
          −
        </button>

        <span>{item.quantity}</span>

        <button
          onClick={() => updateCartQuantity(item.id, item.quantity + 1)}
          aria-label="Increase quantity"
          disabled={cartLoading}
        >
          +
        </button>
      </div>
    </div>

    <strong>₹{item.total_price.toFixed(2)}</strong>
  </div>
))}
<div className="cart-total">
  <span>Subtotal</span>
  <strong>₹{cart.subtotal.toFixed(2)}</strong>
</div>
<div className="cart-total">
  <span>Delivery fee</span>
  <strong>₹{cart.delivery_fee.toFixed(2)}</strong>
</div>
<div className="cart-total">
  <span>Total</span>
  <strong>₹{cart.total_amount.toFixed(2)}</strong>
</div>
              </div>
            ) : (
              <div className="empty-cart">
                <div className="empty-cart-icon"><ShoppingBag size={30} /></div>
                <h3>Your cart is waiting</h3>
                <p>Ask Twiggy Genie to find a dish and add it to your cart. Your items will appear here.</p>
                <button onClick={() => setCartOpen(false)}>Explore food <ArrowUp size={15} /></button>
              </div>
            )}
          </aside>
        </div>
      )}
    </div>
  )
}

export default App
