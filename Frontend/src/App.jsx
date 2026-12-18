
import { useState } from "react";
import axios from "axios";
import "./App.css";

const API_URL = "http://127.0.0.1:8000";

function App() {
  // Database selection
  const [database, setDatabase] = useState("studentmanagement");

  // Student records
  const [students, setStudents] = useState([]);

  // Excel file
  const [file, setFile] = useState(null);

  // Loading states
  const [isUploading, setIsUploading] = useState(false);
  const [isFetching, setIsFetching] = useState(false);

  // Messages
  const [uploadMessage, setUploadMessage] = useState("");
  const [fetchMessage, setFetchMessage] = useState("");

  // Import status
  const [importStatus, setImportStatus] = useState("");

  // GET API - Fetch students
  const fetchStudents = async () => {
    try {
      setIsFetching(true);
      setFetchMessage("Fetching student records...");

      const response = await axios.get(`${API_URL}/students/`, {
        params: {
          database_key: database,
        },
      });

      setStudents(response.data);

      setFetchMessage(
        `Successfully fetched ${response.data.length} students!`
      );

    } catch (error) {
      console.error("GET API Error:", error);

      setFetchMessage(
        error.response?.data?.detail || "Failed to fetch students."
      );

    } finally {
      setIsFetching(false);
    }
  };

  // POST API - Upload Excel file
  const uploadStudents = async () => {
    if (!file) {
      setUploadMessage("Please select an Excel file first.");
      return;
    }

    const formData = new FormData();

    formData.append("file", file);
    formData.append("database_key", database);

    try {
      setIsUploading(true);
      setUploadMessage("Uploading Excel file...");
      setImportStatus("");

      const response = await axios.post(
        `${API_URL}/students/import`,
        formData
      );

      const jobId = response.data.job_id;

      setUploadMessage("Excel uploaded successfully. Import started!");

      // Check background import status
      let completed = false;

      for (let attempt = 0; attempt < 60; attempt++) {
        await new Promise((resolve) => setTimeout(resolve, 2000));

        const statusResponse = await axios.get(
          `${API_URL}/students/import/status/${jobId}`
        );

        const job = statusResponse.data;

        if (job.status === "completed") {
          setImportStatus("completed");
          setUploadMessage(
            job.message || "Excel import completed successfully!"
          );

          completed = true;

          // Refresh students from the selected database
          await fetchStudents();
          break;
        }

        if (job.status === "failed") {
          setImportStatus("failed");
          setUploadMessage(
            job.message || "Excel import failed."
          );

          completed = true;
          break;
        }
      }

      if (!completed) {
        setImportStatus("processing");
        setUploadMessage(
          `Import is still processing. Job ID: ${jobId}`
        );
      }

    } catch (error) {
      console.error("POST API Error:", error);

      setImportStatus("failed");

      setUploadMessage(
        error.response?.data?.detail || "Excel upload failed."
      );

    } finally {
      setIsUploading(false);
    }
  };

  return (
    <div className="app">

      <h1>Student Management System</h1>

      {/* Database Selection */}
      <div className="database-section">

        <label>Select Database:</label>

        <select
          value={database}
          onChange={(e) => setDatabase(e.target.value)}
          disabled={isUploading || isFetching}
        >
          <option value="studentmanagement">
            Student Management 1
          </option>

          <option value="studentmanagement2">
            Student Management 2
          </option>
        </select>

      </div>

      {/* Excel Upload Section */}
      <div className="upload-section">

        <h2>Upload Excel File</h2>

        <input
          type="file"
          accept=".xlsx,.xls"
          onChange={(e) => {
            setFile(e.target.files[0] || null);
            setUploadMessage("");
            setImportStatus("");
          }}
          disabled={isUploading}
        />

        <button
          onClick={uploadStudents}
          disabled={isUploading}
        >
          {isUploading ? "Processing..." : "Upload Students"}
        </button>

        {uploadMessage && (
          <p className="upload-message">
            {uploadMessage}
          </p>
        )}

        {importStatus === "completed" && (
          <p className="success-message">
            Import completed successfully!
          </p>
        )}

        {importStatus === "failed" && (
          <p className="error-message">
            Import failed. Check the backend logs.
          </p>
        )}

        {importStatus === "processing" && (
          <p className="processing-message">
            Import is still processing. You can check the backend status.
          </p>
        )}

      </div>

      {/* GET Students Section */}
      <div className="students-section">

        <h2>Student Records</h2>

        <button
          onClick={fetchStudents}
          disabled={isFetching || isUploading}
        >
          {isFetching ? "Fetching Students..." : "Fetch Students"}
        </button>

        {fetchMessage && (
          <p className="fetch-message">
            {fetchMessage}
          </p>
        )}

        {/* Students Table */}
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

            {students.length > 0 ? (

              students.map((student) => (
                <tr key={student.id}>
                  <td>{student.id}</td>
                  <td>{student.name}</td>
                  <td>{student.email}</td>
                  <td>{student.age}</td>
                </tr>
              ))

            ) : (

              <tr>
                <td colSpan="4">
                  No students loaded yet.
                </td>
              </tr>

            )}

          </tbody>

        </table>

      </div>

    </div>
  );
}

export default App;
