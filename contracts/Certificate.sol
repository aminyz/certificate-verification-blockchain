pragma solidity ^0.8.0;

contract Certificate {
    struct Cert {
        string studentName;
        string degreeType;
        string issueDate;
        string institution;
        string metadataURI;
        bool exists;
    }

    mapping(string => Cert) private certificates;

    event CertificateIssued(string certificateId, string studentName, string degreeType);

    function issueCertificate(
        string memory _certificateId,
        string memory _studentName,
        string memory _degreeType,
        string memory _issueDate,
        string memory _institution,
        string memory _metadataURI
    ) public {
        require(!certificates[_certificateId].exists, "Certificate already exists");
        certificates[_certificateId] = Cert(_studentName, _degreeType, _issueDate, _institution, _metadataURI, true);
        emit CertificateIssued(_certificateId, _studentName, _degreeType);
    }

    function getCertificate(string memory _certificateId) public view returns (
        string memory studentName,
        string memory degreeType,
        string memory issueDate,
        string memory institution,
        string memory metadataURI,
        bool exists
    ) {
        Cert memory cert = certificates[_certificateId];
        require(cert.exists, "Certificate not found");
        return (cert.studentName, cert.degreeType, cert.issueDate, cert.institution, cert.metadataURI, cert.exists);
    }
}