fetch("attendance.csv")
.then(response => response.text())
.then(data => {

    const rows = data.split("\n");

    const tableHead = document.querySelector("#attendanceTable thead");
    const tableBody = document.querySelector("#attendanceTable tbody");

    rows.forEach((row, index) => {

        const columns = row.split(",");

        const tr = document.createElement("tr");

        columns.forEach(col => {

            const cell = document.createElement(index === 0 ? "th" : "td");

            cell.textContent = col;

            tr.appendChild(cell);

        });

        if(index === 0)
            tableHead.appendChild(tr);
        else
            tableBody.appendChild(tr);

    });

});