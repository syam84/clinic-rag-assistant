import './App.css'


function ClinicHeader({clinicName}){
  return(
    <>
      <header>
          <h1 id="main-header">{clinicName}</h1>
      </header>
    </>
  )
}
function CardSection() {
  const cards = [
    { id: 1, title: 'Appointments', description: 'Book, change, or cancel visits' },
    { id: 2, title: 'Laboratory', description: 'Find test preparation and report collection information' },
    { id: 3, title: 'Pharmacy', description: 'Check pharmacy hours, prescription collection, and refill guidance' },
  ];

  return (
    <section className="cards-section" id="services">
      <h2>Our services</h2>
      <div className="cards-grid">
        {cards.map((card) => (
          <article key={card.id} className="card">
            <h3>{card.title}</h3>
            <p>{card.description}</p>
          </article>
        ))}
      </div>
    </section>
  );
}

function VisitInformation(){
    return(
      <section id="visitor-information" className="center-section">
        <h2>Information for Visitors</h2>
        <div className="list_grid">
            <ul>
              <li>Clinic hours: weekdays 8:30 AM–6:00 PM; Saturday 9:00 AM–1:00 PM</li>
              <li>Reception: 000-555-0142</li>
              <li>Pharmacy hours: weekdays 9:00 AM–5:30 PM; Saturday 9:00 AM–12:30 PM</li>
            </ul>
        </div>
      </section>
    )
}

function App() {
  return (
    <>
      <section id="center">
        <ClinicHeader clinicName="GreenCare Clinic" />
        <div className="hero">
            <h2>Care, made easier.</h2>
            <p>
              Book appointments, explore clinic services, and find clear answers from GreenCare’s clinic information.
            </p>
            <a href="#" className="hero-primary">Book appointments</a>
            <a href="#" className="hero-secondary">Ask the clinic assistant</a>
        </div>
      </section>    
      <CardSection /> 
      <VisitInformation /> 
    </>
  )
}


export default App
