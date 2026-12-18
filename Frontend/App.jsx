
import { useState } from "react";
import "./App.css";

function App() {
  const [database, setDatabase] = useState("studentmanagement");

  return (
    <div className="app">
      <h1>Student Management System</h1>

      <div className="database-section">
        <label>Select Database:</label>

        <select
          value={database}
          onChange={(e) => setDatabase(e.target.value)}
        >
          <option value="studentmanagement">
            Student Management 1
          </option>

          <option value="studentmanagement2">
            Student Management 2
          </option>
        </select>
      </div>

      <div className="upload-section">
        <h2>Upload Excel File</h2>
        <input type="file" accept=".xlsx,.xls" />
        <button>Upload Students</button>
      </div>

      <div className="students-section">
        <h2>Student Records</h2>
        <button>Fetch Students</button>

        <table>
          <thead>
            <tr>
              <th>ID</th>
              <th>Name</th>
              <th>Email</th>
              <th>Age</th>
            </tr>
          </thead>

          <tbody>
            <tr>
              <td colSpan="4">No students loaded yet.</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  );
}

export default App;
    