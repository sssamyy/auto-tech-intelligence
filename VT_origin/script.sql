-- Connexion en tant qu'administrateur (exemple avec SYSTEM)
CREATE USER Master IDENTIFIED BY MasterPassword;

-- Attribution des privilèges
GRANT CONNECT, RESOURCE, DBA TO Master;

-- Création de la table Wilaya
CREATE TABLE Wilaya (
    CodeWilaya NUMBER(5) PRIMARY KEY,
    NomWilaya VARCHAR2(100)
);

-- Création de la table Ville
CREATE TABLE Ville (
    CodeVille NUMBER(5) PRIMARY KEY,
    NomVille VARCHAR2(100),
    CodeWilaya NUMBER(5),
    CONSTRAINT fk_Ville_Wilaya FOREIGN KEY (CodeWilaya)
    REFERENCES Wilaya(CodeWilaya)
);
-- Création de la table Producteur
CREATE TABLE Producteur (
    CodeProducteur NUMBER(5) PRIMARY KEY,
    NomProducteur VARCHAR2(100)
);
-- Création de la table Médicament
CREATE TABLE Medicament (
    CodeMedicament NUMBER(5) PRIMARY KEY,
    NomMedicament VARCHAR2(100),
    Generique NUMBER(1) CHECK (Generique IN (0, 1))
);

-- Création de la table TypeMédicament
CREATE TABLE TypeMedicament (
    CodeTypeMedicament NUMBER(5) PRIMARY KEY,
    TypeMedicament VARCHAR2(100)
);

-- Relation entre Médicament et TypeMédicament
CREATE TABLE Appartient (
    CodeMedicament NUMBER(5),
    CodeTypeMedicament NUMBER(5),
    PRIMARY KEY (CodeMedicament, CodeTypeMedicament),
    CONSTRAINT fk_Appartient_Medicament FOREIGN KEY (CodeMedicament) REFERENCES Medicament(CodeMedicament),
    CONSTRAINT fk_Appartient_TypeMedicament FOREIGN KEY (CodeTypeMedicament) REFERENCES TypeMedicament(CodeTypeMedicament)
);

-- Création de la table Spécialité
CREATE TABLE Specialite (
    CodeSpecialite NUMBER(5) PRIMARY KEY,
    NomSpecialite VARCHAR2(100)
);

-- Création de la table Médecin
CREATE TABLE Medecin (
    CodeMedecin NUMBER(5) PRIMARY KEY,
    NomMedecin VARCHAR2(100),
    CodeSpecialite NUMBER(5),
    CONSTRAINT fk_Medecin_Specialite FOREIGN KEY (CodeSpecialite) REFERENCES Specialite(CodeSpecialite)
);

-- Création de la table Patient
CREATE TABLE Patient (
    CodePatient NUMBER(5) PRIMARY KEY,
    NomPatient VARCHAR2(100),
    DateNaiss DATE,
    SexePatient CHAR(1) CHECK (SexePatient IN ('M', 'F'))
);

-- Création de la table Ordonnance
CREATE TABLE Ordonnance (
    CodeOrdonnance NUMBER(5) PRIMARY KEY,
    DateOrdonnance DATE,
    CodeMedecin NUMBER(5),
    CodePatient NUMBER(5),
    CONSTRAINT fk_Ordonnance_Medecin FOREIGN KEY (CodeMedecin) REFERENCES Medecin(CodeMedecin),
    CONSTRAINT fk_Ordonnance_Patient FOREIGN KEY (CodePatient) REFERENCES Patient(CodePatient)
);

-- Création de la table Pharmacie
CREATE TABLE Pharmacie (
    CodePharmacie NUMBER(5) PRIMARY KEY,
    NomPharmacie VARCHAR2(100),
    CodeVille NUMBER(5),
    CONSTRAINT fk_Pharmacie_Ville FOREIGN KEY (CodeVille) REFERENCES Ville(CodeVille)
);

-- Création de la table Boite_Médicament
CREATE TABLE Boite_Medicament (
    CodeBoite NUMBER(5) PRIMARY KEY,
    Prix NUMBER(10, 2),
    PrdRef VARCHAR2(100),
    CodeMedicament NUMBER(5),
    CONSTRAINT fk_Boite_Medicament_Medicament FOREIGN KEY (CodeMedicament) REFERENCES Medicament(CodeMedicament)
);

-- Relation entre Pharmacie et Boite_Médicament
CREATE TABLE Est_Achetee (
    CodePharmacie NUMBER(5),
    CodeBoite NUMBER(5),
    PRIMARY KEY (CodePharmacie, CodeBoite),
    CONSTRAINT fk_Est_Achetee_Pharmacie FOREIGN KEY (CodePharmacie) REFERENCES Pharmacie(CodePharmacie),
    CONSTRAINT fk_Est_Achetee_Boite_Medicament FOREIGN KEY (CodeBoite) REFERENCES Boite_Medicament(CodeBoite)
);

-- Relation entre Ordonnance et Boite_Médicament
CREATE TABLE Comporte (
    CodeOrdonnance NUMBER(5),
    CodeBoite NUMBER(5),
    Quantite NUMBER(5),
    Dosage VARCHAR2(50),
    PRIMARY KEY (CodeOrdonnance, CodeBoite),
    CONSTRAINT fk_Comporte_Ordonnance FOREIGN KEY (CodeOrdonnance) REFERENCES Ordonnance(CodeOrdonnance),
    CONSTRAINT fk_Comporte_Boite_Medicament FOREIGN KEY (CodeBoite) REFERENCES Boite_Medicament(CodeBoite)
);

--remplir patient
DECLARE
    p_nom VARCHAR2(100);
    p_date DATE;
    p_sexe CHAR(1);
BEGIN
    FOR i IN 1..150566 LOOP
        SELECT dbms_random.string('U', 10) INTO p_nom FROM dual;
        SELECT TO_DATE(TRUNC(dbms_random.value(1, 36500)), 'YYYY-MM-DD') INTO p_date FROM dual;
        SELECT CASE MOD(i, 2) WHEN 0 THEN 'M' ELSE 'F' END INTO p_sexe FROM dual;
        INSERT INTO Patient VALUES (i, p_nom, p_date, p_sexe);
    END LOOP;
    COMMIT;
END;


--type medoc
SELECT DISTINCT tm.TypeMédicament
FROM Ordonnance o
JOIN Comporte c ON o.CodeOrdonnance = c.CodeOrdonnance
JOIN BoîteMédicament bm ON c.CodeBoîte = bm.CodeBoîte
JOIN Médicament m ON bm.CodeMédicament = m.CodeMédicament
JOIN TypeMédicament tm ON m.CodeTypeMédicament = tm.CodeTypeMédicament
WHERE o.DateOrdonnance BETWEEN TO_DATE('2023-01-01', 'YYYY-MM-DD') 
                           AND TO_DATE('2024-05-30', 'YYYY-MM-DD');

--generique de medox
SELECT COUNT(DISTINCT m.CodeMédicament)
FROM Ordonnance o
JOIN Comporte c ON o.CodeOrdonnance = c.CodeOrdonnance
JOIN BoîteMédicament bm ON c.CodeBoîte = bm.CodeBoîte
JOIN Médicament m ON bm.CodeMédicament = m.CodeMédicament
WHERE o.CodeMédecin = 155 AND m.Générique = 1;


