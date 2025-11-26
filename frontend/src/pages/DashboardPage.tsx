import { NavBar } from '../components/NavBar'

export function DashboardPage() {
  return (
    <>
      <NavBar />
      <div className="container">
        <h2>Warehouse Knowledge Assistant</h2>
        <div className="card">
          <p>
            Upload SOPs, safety procedures, and process documents. Team members can ask operational
            questions and see which documents were used to answer.
          </p>
        </div>
      </div>
    </>
  )
}
