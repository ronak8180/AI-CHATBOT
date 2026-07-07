import React, { useState, useEffect, useRef } from 'react';
import axios from 'axios';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import './App.css';

function App() {
  const [currentPage, setCurrentPage] = useState('home'); // 'home', 'chat', 'about', 'help'
  const [userProfile, setUserProfile] = useState(() => {
    const saved = sessionStorage.getItem('collegehub_profile');
    return saved ? JSON.parse(saved) : null;
  });

  const [messages, setMessages] = useState(() => {
    const savedProfile = sessionStorage.getItem('collegehub_profile');
    if (savedProfile) {
      const profile = JSON.parse(savedProfile);
      return [
        { text: `Welcome back, **${profile.name}**! I'm your College Assistant. How can I help you today?`, isUser: false, sources: [] }
      ];
    }
    return [];
  });

  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);
  const messagesEndRef = useRef(null);

  // Form states
  const [formName, setFormName] = useState('');
  const [formCity, setFormCity] = useState('');
  const [formMobile, setFormMobile] = useState('');
  const [formInquiry, setFormInquiry] = useState('');
  const [formError, setFormError] = useState('');
  const [isSubmittingForm, setIsSubmittingForm] = useState(false);

  const handleFormSubmit = async (e) => {
    e.preventDefault();
    if (!formName.trim() || !formCity.trim() || !formMobile.trim() || !formInquiry) {
      setFormError('All fields are required');
      return;
    }

    // Validate phone number (basic 10 digit validation)
    const phoneRegex = /^[0-9]{10}$/;
    if (!phoneRegex.test(formMobile.trim())) {
      setFormError('Please enter a valid 10-digit mobile number');
      return;
    }

    const profileData = {
      name: formName.trim(),
      city: formCity.trim(),
      mobile: formMobile.trim(),
      inquiry: formInquiry
    };

    setIsSubmittingForm(true);
    setFormError('');

    try {
      // Submit registration to backend database
      await axios.post('http://localhost:8000/submit-profile', profileData);

      sessionStorage.setItem('collegehub_profile', JSON.stringify(profileData));
      setUserProfile(profileData);

      // Trigger initial welcome message
      const welcomeMsg = `Hello **${profileData.name}** from **${profileData.city}**! Welcome to CollegeHub.\n\nSince you are interested in **${profileData.inquiry}**, let me fetch the most relevant details for you.`;
      setMessages([{ text: welcomeMsg, isUser: false, sources: [] }]);

      // Trigger automatic inquiry search based on their selection
      const autoQueries = {
        'Fees Structure': 'What is the fee structure?',
        'Syllabus details': 'what is Diploma syllabus of computer science',
        'Exam Rules': 'What are the exam rules?',
        'Hostel & Accommodation': 'Tell me about Hostel rules',
        'Admission process': 'What are the admission rules?',
        'Scholarship details': 'List the documents required for scholarship',
        'Placement & Careers': 'What are the placement details?'
      };

      const targetQuery = autoQueries[profileData.inquiry];
      if (targetQuery) {
        setTimeout(() => {
          handleSend(targetQuery);
        }, 500);
      }
    } catch (err) {
      console.error(err);
      const errorMessage = err.response?.data?.detail || 'Failed to submit registration. Please make sure the backend is running.';
      setFormError(errorMessage);
    } finally {
      setIsSubmittingForm(false);
    }
  };

  const handleResetProfile = () => {
    if (window.confirm('Are you sure you want to reset your profile details? This will clear your chat history.')) {
      sessionStorage.removeItem('collegehub_profile');
      setUserProfile(null);
      setMessages([]);
      setFormName('');
      setFormCity('');
      setFormMobile('');
      setFormInquiry('');
    }
  };

  const suggestedQuestions = [
    "What is the fee structure?",
    "Tell me about Hostel rules",
    "What is the attendance policy?",
    "Show me the syllabus for IT"
  ];

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    if (currentPage === 'chat') {
      scrollToBottom();
    }
  }, [messages, isLoading, currentPage]);

  const handleSend = async (textToQuery) => {
    const query = textToQuery || input;
    if (!query.trim() || isLoading) return;

    const userMessage = { text: query, isUser: true, sources: [] };
    setMessages(prev => [...prev, userMessage]);
    setInput('');
    setIsLoading(true);
    setError(null);

    try {
      const response = await axios.post('http://localhost:8000/chat', {
        query: query
      });

      const botMessage = {
        text: response.data.answer,
        isUser: false,
        sources: response.data.sources || []
      };

      setMessages(prev => [...prev, botMessage]);
    } catch (err) {
      console.error(err);
      const errorMessage = err.response?.data?.detail || 'Server error. Please ensure the backend is running at http://localhost:8000';
      setError(errorMessage);
    } finally {
      setIsLoading(false);
    }
  };

  const renderContent = () => {
    switch (currentPage) {
      case 'home':
        return (
          <div className="home-welcome-container">
            <div className="home-welcome-card">
              <div className="logo-icon-large" style={{ overflow: 'hidden' }}>
                <img 
                  src="/Logo.png" 
                  alt="MS Bidve Engineering College Logo" 
                  style={{ width: '100%', height: '100%', objectFit: 'cover', borderRadius: '24px' }} 
                />
              </div>
              <h1 className="home-title">Welcome</h1>
              <h2 className="home-college-subtitle">MS Bidve Engineering College</h2>
              
              <div className="home-actions">
                <button className="cta-btn primary-cta" onClick={() => setCurrentPage('chat')}>
                  💬 Start Chat
                </button>
                <a 
                  href="https://www.msbecl.ac.in/" 
                  target="_blank" 
                  rel="noopener noreferrer" 
                  className="cta-btn secondary-cta"
                >
                  🌐 More Details
                </a>
              </div>

              <div className="home-contact-info">
                <div className="contact-item">
                  <span className="contact-icon">✉️</span>
                  <a href="https://www.msbecl.ac.in/" target="_blank" rel="noopener noreferrer" className="contact-link">
                    https://www.msbecl.ac.in/
                  </a>
                </div>
                <div className="contact-item">
                  <span className="contact-icon">📞</span>
                  <span className="contact-text">(02382) 221255</span>
                </div>
              </div>
            </div>
          </div>
        );
      case 'about':
        return (
          <div className="premium-page-content">
            <div className="about-hero-card">
              <div className="about-hero-content">
                <span className="premium-badge">Next-Gen AI Assistant</span>
                <h2 className="about-hero-title">About CollegeHub</h2>
                <p className="about-hero-desc">
                  CollegeHub is a next-generation AI assistant built to bridge the gap between complex college documentation and student queries. By leveraging state-of-the-art Large Language Models (LLMs), we provide instant, verified answers.
                </p>
              </div>
            </div>
            
            <div className="about-grid">
              <section className="about-section-card how-it-works">
                <h3 className="section-card-title">⚙️ How It Works</h3>
                <p>
                  We use a technique called <strong>RAG (Retrieval-Augmented Generation)</strong>. Instead of relying on general knowledge, the AI specifically looks through your college's official PDFs to find the most relevant information before generating a response.
                </p>
                <div className="timeline-steps">
                  <div className="timeline-step">
                    <span className="step-num">1</span>
                    <span className="step-label">Upload PDFs</span>
                  </div>
                  <div className="timeline-step">
                    <span className="step-num">2</span>
                    <span className="step-label">Vector indexing</span>
                  </div>
                  <div className="timeline-step">
                    <span className="step-num">3</span>
                    <span className="step-label">RAG QA Retrieval</span>
                  </div>
                </div>
              </section>

              <section className="about-section-card tech-stack-card">
                <h3 className="section-card-title">🛠️ Tech Stack</h3>
                <p className="tech-desc">Engineered with high performance production tools for accuracy and scale.</p>
                <div className="tech-badges">
                  <div className="tech-badge-item">
                    <span className="tech-badge-dot"></span> React 18
                  </div>
                  <div className="tech-badge-item">
                    <span className="tech-badge-dot"></span> FastAPI
                  </div>
                  <div className="tech-badge-item">
                    <span className="tech-badge-dot"></span> LangChain
                  </div>
                  <div className="tech-badge-item">
                    <span className="tech-badge-dot"></span> Google Gemini 1.5
                  </div>
                  <div className="tech-badge-item">
                    <span className="tech-badge-dot"></span> FAISS Vector DB
                  </div>
                </div>
              </section>
            </div>

            <div className="premium-feature-grid">
              <div className="premium-feature-card">
                <div className="prem-card-icon">📚</div>
                <h4>Smart Retrieval</h4>
                <p>Processes complex PDFs including Fee Structures, Syllabuses, and Academic Rules with high precision.</p>
              </div>
              <div className="premium-feature-card">
                <div className="prem-card-icon">🛡️</div>
                <h4>Verified Accuracy</h4>
                <p>Every response is cross-referenced with official documents to minimize AI hallucinations.</p>
              </div>
              <div className="premium-feature-card">
                <div className="prem-card-icon">⚡</div>
                <h4>Instant Access</h4>
                <p>No more searching through 50-page PDFs. Get the exact page number and answer in seconds.</p>
              </div>
            </div>
          </div>
        );
      case 'help':
        return (
          <div className="premium-page-content">
            <div className="help-hero-card">
              <span className="premium-badge">Support Center</span>
              <h2>Help Center</h2>
              <p className="subtitle">Master the art of querying your college assistant.</p>
            </div>
            
            <div className="help-grid-layout">
              <div className="help-cards-col">
                <div className="help-card-block tips-block">
                  <h3>💡 Tips for Best Results</h3>
                  <div className="tips-list">
                    <div className="tip-item">
                      <span className="tip-badge">1</span>
                      <div className="tip-info">
                        <strong>Be Specific:</strong> Mention your department (e.g., "Syllabus for Mechanical" instead of just "Syllabus").
                      </div>
                    </div>
                    <div className="tip-item">
                      <span className="tip-badge">2</span>
                      <div className="tip-info">
                        <strong>Keywords Matter:</strong> Use terms like "Fees", "Attendance", "Hostel", or "Admission".
                      </div>
                    </div>
                    <div className="tip-item">
                      <span className="tip-badge">3</span>
                      <div className="tip-info">
                        <strong>Check Sources:</strong> Always click on the source chips to see which document the info came from.
                      </div>
                    </div>
                  </div>
                </div>

                <div className="help-card-block queries-block">
                  <h3>📝 Example Queries</h3>
                  <p className="queries-desc">Click any query below to run it instantly in the AI Chatbot!</p>
                  <div className="interactive-query-list">
                    <button 
                      className="query-item-btn" 
                      onClick={() => {
                        setCurrentPage('chat');
                        setTimeout(() => handleSend("What is the fee structure?"), 100);
                      }}
                    >
                      "What is the fee structure?" <span>→</span>
                    </button>
                    <button 
                      className="query-item-btn" 
                      onClick={() => {
                        setCurrentPage('chat');
                        setTimeout(() => handleSend("Tell me about Hostel rules"), 100);
                      }}
                    >
                      "Tell me about Hostel rules" <span>→</span>
                    </button>
                    <button 
                      className="query-item-btn" 
                      onClick={() => {
                        setCurrentPage('chat');
                        setTimeout(() => handleSend("What is the attendance policy?"), 100);
                      }}
                    >
                      "What is the attendance policy?" <span>→</span>
                    </button>
                    <button 
                      className="query-item-btn" 
                      onClick={() => {
                        setCurrentPage('chat');
                        setTimeout(() => handleSend("Show me the syllabus for computer science"), 100);
                      }}
                    >
                      "Show me the syllabus for computer science" <span>→</span>
                    </button>
                  </div>
                </div>
              </div>

              <div className="help-card-block faq-block">
                <h3>❓ Frequently Asked Questions</h3>
                <div className="faq-grid">
                  <div className="faq-card-item">
                    <h4>What if the bot says "Not found"?</h4>
                    <p>This means the information isn't in the uploaded PDFs. Contact the administration office for further details.</p>
                  </div>
                  <div className="faq-card-item">
                    <h4>Is the fee data up to date?</h4>
                    <p>The bot uses the documents provided by the college. Check the "Academic Year" mentioned in the response.</p>
                  </div>
                </div>
              </div>
            </div>
          </div>
        );
      case 'chat':
      default:
        if (!userProfile) {
          return (
            <div className="chat-onboarding-wrapper">
              <div className="onboarding-card">
                <div className="onboarding-header">
                  <div className="logo-icon" style={{ overflow: 'hidden' }}>
                    <img 
                      src="/Logo.png" 
                      alt="College Logo" 
                      style={{ width: '100%', height: '100%', objectFit: 'cover', borderRadius: '18px' }} 
                    />
                  </div>
                  <h2>Welcome to CollegeHub</h2>
                  <p>Please share a few details to help us customize your chatbot experience.</p>
                </div>

                <form onSubmit={handleFormSubmit} className="onboarding-form">
                  <div className="form-group">
                    <label htmlFor="name">Full Name</label>
                    <input
                      type="text"
                      id="name"
                      placeholder="Enter your name"
                      value={formName}
                      onChange={(e) => setFormName(e.target.value)}
                      disabled={isSubmittingForm}
                      required
                    />
                  </div>

                  <div className="form-group-row">
                    <div className="form-group">
                      <label htmlFor="city">City</label>
                      <input
                        type="text"
                        id="city"
                        placeholder="e.g. Pune"
                        value={formCity}
                        onChange={(e) => setFormCity(e.target.value)}
                        disabled={isSubmittingForm}
                        required
                      />
                    </div>

                    <div className="form-group">
                      <label htmlFor="mobile">Mobile Number</label>
                      <input
                        type="tel"
                        id="mobile"
                        placeholder="10-digit number"
                        value={formMobile}
                        onChange={(e) => setFormMobile(e.target.value)}
                        disabled={isSubmittingForm}
                        required
                      />
                    </div>
                  </div>

                  <div className="form-group">
                    <label htmlFor="inquiry">What are you inquiring about?</label>
                    <select
                      id="inquiry"
                      value={formInquiry}
                      onChange={(e) => setFormInquiry(e.target.value)}
                      disabled={isSubmittingForm}
                      required
                    >
                      <option value="">-- Select Inquiry Type --</option>
                      <option value="Fees Structure">Fees Structure</option>
                      <option value="Syllabus details">Syllabus details</option>
                      <option value="Exam Rules">Exam Rules</option>
                      <option value="Hostel & Accommodation">Hostel & Accommodation</option>
                      <option value="Admission process">Admission process</option>
                      <option value="Scholarship details">Scholarship details</option>
                      <option value="Placement & Careers">Placement & Careers</option>
                      <option value="Other Queries">Other Queries</option>
                    </select>
                  </div>

                  {formError && <div className="form-error">{formError}</div>}

                  <button type="submit" className="submit-btn" disabled={isSubmittingForm}>
                    {isSubmittingForm ? 'Registering...' : 'Start Chatting'}
                  </button>
                </form>
              </div>
            </div>
          );
        }
        return (
          <>
            <main className="messages-list">
              {messages.map((msg, idx) => (
                <div key={idx} className={`message-wrapper ${msg.isUser ? 'user' : 'bot'}`}>
                  <div className={`message ${msg.isUser ? 'user' : 'bot'}`}>
                    <div className="markdown-content">
                      <ReactMarkdown remarkPlugins={[remarkGfm]}>
                        {msg.text}
                      </ReactMarkdown>
                    </div>
                    {msg.sources && msg.sources.length > 0 && (
                      <div className="sources">
                        <div className="sources-title">Sources Found:</div>
                        <div className="sources-chips">
                          {msg.sources.map((source, sIdx) => (
                            <span key={sIdx} className="source-chip">{source}</span>
                          ))}
                        </div>
                      </div>
                    )}
                  </div>
                </div>
              ))}
              {isLoading && (
                <div className="message-wrapper bot">
                  <div className="message bot">
                    <div className="loading-dots">
                      <div className="dot"></div>
                      <div className="dot"></div>
                      <div className="dot"></div>
                    </div>
                  </div>
                </div>
              )}
              {error && <div className="error-message">{error}</div>}
              <div ref={messagesEndRef} />
            </main>

            {messages.length < 3 && !isLoading && (
              <div className="suggested-questions">
                <p>Try asking:</p>
                <div className="chips">
                  {suggestedQuestions.map((q, i) => (
                    <button key={i} onClick={() => handleSend(q)} className="suggestion-chip">{q}</button>
                  ))}
                </div>
              </div>
            )}

            <form className="input-area" onSubmit={(e) => { e.preventDefault(); handleSend(); }}>
              <input
                type="text"
                placeholder="Ask about fees, admissions, rules..."
                value={input}
                onChange={(e) => setInput(e.target.value)}
                disabled={isLoading}
              />
              <button type="submit" disabled={isLoading || !input.trim()}>
                {isLoading ? '...' : 'Send'}
              </button>
            </form>
          </>
        );
    }
  };



  return (
    <div className="app-layout">
      <aside className="sidebar">
        <div className="sidebar-brand">
          <img 
            src="/Logo.png" 
            alt="College Logo" 
            style={{ width: '32px', height: '32px', objectFit: 'cover', borderRadius: '8px' }} 
          />
          <span>CollegeHub</span>
        </div>
        <nav className="sidebar-nav">
          <button 
            className={currentPage === 'home' ? 'active' : ''} 
            onClick={() => setCurrentPage('home')}
          >
            Home
          </button>
          <button 
            className={currentPage === 'chat' ? 'active' : ''} 
            onClick={() => setCurrentPage('chat')}
          >
            Chat
          </button>
          <button 
            className={currentPage === 'about' ? 'active' : ''} 
            onClick={() => setCurrentPage('about')}
          >
            About
          </button>
          <button 
            className={currentPage === 'help' ? 'active' : ''} 
            onClick={() => setCurrentPage('help')}
          >
            Help
          </button>
        </nav>
        {userProfile && (
          <div className="sidebar-profile">
            <div className="profile-avatar">
              {userProfile.name.charAt(0).toUpperCase()}
            </div>
            <div className="profile-info">
              <div className="profile-name">{userProfile.name}</div>
              <div className="profile-city">{userProfile.city}</div>
            </div>
            <button className="profile-edit-btn" onClick={handleResetProfile} title="Reset Profile/Details">
              ⚙️
            </button>
          </div>
        )}
        <div className="sidebar-footer">
          v1.0.0
        </div>
      </aside>

      <div className="main-container">
        <header className="main-header">
          <h1>{currentPage.charAt(0).toUpperCase() + currentPage.slice(1)}</h1>
          <div className="status-indicator">
            <div className="status-dot online"></div>
            <span>System Online</span>
          </div>
        </header>

        {renderContent()}
      </div>
    </div>
  );
}

export default App;
