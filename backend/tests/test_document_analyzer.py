from app.analyzer.document_analyzer import DocumentAnalyzer


def test_analyzer_detection():
    sample_html = """
    <!DOCTYPE html>
    <html>
    <head><title>CBSE Class 11 Commerce Syllabus</title></head>
    <body>
      <nav><a href="/">Home</a></nav>
      <h1>CBSE Class 11 Commerce Syllabus</h1>
      <p>This is an overview of the syllabus for Class 11 Commerce students.</p>

      <h2>Accountancy</h2>
      <p>Details about Accountancy syllabus.</p>
      <table>
        <caption>Accountancy Syllabus</caption>
        <thead>
          <tr><th>Unit No</th><th>Unit Name</th><th>Marks</th></tr>
        </thead>
        <tbody>
          <tr><td>1</td><td>Theoretical Framework</td><td>12</td></tr>
          <tr><td>2</td><td>Accounting Process</td><td>44</td></tr>
        </tbody>
      </table>

      <h2>Business Studies</h2>
      <p>Details about Business Studies.</p>
      <table>
        <thead>
          <tr><th>Part</th><th>Title</th><th>Marks</th></tr>
        </thead>
        <tbody>
          <tr><td>A</td><td>Foundations of Business</td><td>40</td></tr>
          <tr><td>B</td><td>Corporate Organisation</td><td>40</td></tr>
        </tbody>
      </table>

      <h2>Economics</h2>
      <table>
        <thead>
          <tr><th>Part</th><th>Subject</th><th>Marks</th></tr>
        </thead>
        <tbody>
          <tr><td>A</td><td>Statistics for Economics</td><td>40</td></tr>
          <tr><td>B</td><td>Microeconomics</td><td>40</td></tr>
        </tbody>
      </table>
    </body>
    </html>
    """

    metadata = {
        "url": "https://www.toprankers.com/cbse-class-11-commerce-syllabus",
        "domain": "www.toprankers.com",
        "status_code": 200,
        "fetch_method": "http"
    }

    doc = DocumentAnalyzer.analyze(sample_html, metadata)

    assert doc.page.title == "CBSE Class 11 Commerce Syllabus"
    assert doc.statistics.tables_count == 3
    assert doc.statistics.headings_count == 4
    assert len(doc.content.tables) == 3

    # Table 1
    t1 = doc.content.tables[0]
    assert t1.title == "Accountancy Syllabus"
    assert t1.rows == 2
    assert t1.columns == 3
    assert t1.headers == ["Unit No", "Unit Name", "Marks"]
    assert t1.data[0] == ["1", "Theoretical Framework", "12"]

    # Check navigation noise tag
    links = doc.content.links
    if links:
        assert links[0].is_noise is True
