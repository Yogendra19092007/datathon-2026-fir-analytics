-- ============================================================================
-- SQL DDL Script for Police FIR System
-- Dialect: PostgreSQL (Standard SQL compatible with minimal SQL Server modifications)
--
-- Notes for SQL Server Migration:
-- 1. Replace type BOOLEAN with BIT.
-- 2. Replace type TEXT with NVARCHAR(MAX).
-- 3. Replace type TIMESTAMP/DATE with DATETIME/DATE.
-- ============================================================================

-- ----------------------------------------------------------------------------
-- 1. Master & Lookup Tables
-- ----------------------------------------------------------------------------

-- Table: GenderMaster
CREATE TABLE GenderMaster (
    GenderID INT PRIMARY KEY,
    GenderName VARCHAR(50) NOT NULL
);

-- Table: BloodGroupMaster
CREATE TABLE BloodGroupMaster (
    BloodGroupID INT PRIMARY KEY,
    BloodGroupName VARCHAR(20) NOT NULL
);

-- Table: CasteMaster
-- Stores classification details for castes.
CREATE TABLE CasteMaster (
    caste_master_id INT PRIMARY KEY,
    caste_master_name VARCHAR(100) NOT NULL
);

-- Table: ReligionMaster
-- Stores religion master lookup details.
CREATE TABLE ReligionMaster (
    ReligionID INT PRIMARY KEY,
    ReligionName VARCHAR(100) NOT NULL
);

-- Table: OccupationMaster
-- Stores occupation lookup details.
CREATE TABLE OccupationMaster (
    OccupationID INT PRIMARY KEY,
    OccupationName VARCHAR(100) NOT NULL
);

-- Table: CaseStatusMaster
-- Stores case status lookup values (e.g., Investigation, Chargesheeted, Closed).
CREATE TABLE CaseStatusMaster (
    CaseStatusID INT PRIMARY KEY,
    CaseStatusName VARCHAR(100) NOT NULL
);

-- Table: State
-- Stores administrative states.
CREATE TABLE State (
    StateID INT PRIMARY KEY,
    StateName VARCHAR(100) NOT NULL,
    NationalityID INT NOT NULL,
    Active BOOLEAN NOT NULL -- In SQL Server, use BIT
);

-- Table: District
-- Stores districts within a state.
CREATE TABLE District (
    DistrictID INT PRIMARY KEY,
    DistrictName VARCHAR(100) NOT NULL,
    Active BOOLEAN NOT NULL, -- In SQL Server, use BIT
    StateID INT NOT NULL,
    CONSTRAINT FK_District_State FOREIGN KEY (StateID) REFERENCES State (StateID)
);

-- Table: Court
-- Stores courts associated with states and districts.
CREATE TABLE Court (
    CourtID INT PRIMARY KEY,
    CourtName VARCHAR(255) NOT NULL,
    Active BOOLEAN NOT NULL, -- In SQL Server, use BIT
    DistrictID INT NOT NULL,
    StateID INT NOT NULL,
    CONSTRAINT FK_Court_District FOREIGN KEY (DistrictID) REFERENCES District (DistrictID),
    CONSTRAINT FK_Court_State FOREIGN KEY (StateID) REFERENCES State (StateID)
);

-- Table: UnitType
-- Classifies units (e.g., Police Station, Circle Office, District Office).
CREATE TABLE UnitType (
    UnitTypeID INT PRIMARY KEY,
    UnitTypeName VARCHAR(100) NOT NULL,
    CityDistState VARCHAR(100) NOT NULL,
    Hierarchy INT NOT NULL,
    Active BOOLEAN NOT NULL -- In SQL Server, use BIT
);

-- Table: Rank
-- Stores officer ranks.
CREATE TABLE Rank (
    RankID INT PRIMARY KEY,
    RankName VARCHAR(100) NOT NULL,
    Hierarchy INT NOT NULL,
    Active BOOLEAN NOT NULL -- In SQL Server, use BIT
);

-- Table: Designation
-- Stores job designations for employees.
CREATE TABLE Designation (
    DesignationID INT PRIMARY KEY,
    DesignationName VARCHAR(100) NOT NULL,
    Active BOOLEAN NOT NULL, -- In SQL Server, use BIT
    SortOrder INT NOT NULL
);

-- Table: CaseCategory
-- Stores major categories for cases.
CREATE TABLE CaseCategory (
    CaseCategoryID INT PRIMARY KEY,
    LookupValue VARCHAR(255) NOT NULL
);

-- Table: GravityOffence
-- Categorizes the severity or gravity of offences (e.g., Heinous, Non-Heinous).
CREATE TABLE GravityOffence (
    GravityOffenceID INT PRIMARY KEY,
    LookupValue VARCHAR(255) NOT NULL
);

-- Table: Act
-- Reference table for legal Acts (e.g., IPC, CrPC, Arms Act).
CREATE TABLE Act (
    ActCode VARCHAR(50) PRIMARY KEY,
    ActDescription VARCHAR(255) NOT NULL,
    ShortName VARCHAR(100) NOT NULL,
    Active BOOLEAN NOT NULL -- In SQL Server, use BIT
);

-- Table: Section
-- Sections corresponding to Acts.
-- Composite primary key (ActCode, SectionCode) handles duplicate sections across different acts.
CREATE TABLE Section (
    ActCode VARCHAR(50) NOT NULL,
    SectionCode VARCHAR(50) NOT NULL,
    SectionDescription VARCHAR(255) NOT NULL,
    Active BOOLEAN NOT NULL, -- In SQL Server, use BIT
    PRIMARY KEY (ActCode, SectionCode),
    CONSTRAINT FK_Section_Act FOREIGN KEY (ActCode) REFERENCES Act (ActCode)
);

-- Table: CrimeHead
-- Stores major crime heads / crime group names.
CREATE TABLE CrimeHead (
    CrimeHeadID INT PRIMARY KEY,
    CrimeGroupName VARCHAR(255) NOT NULL,
    Active BOOLEAN NOT NULL -- In SQL Server, use BIT
);

-- Table: CrimeSubHead
-- Sub-classification of crime heads.
CREATE TABLE CrimeSubHead (
    CrimeSubHeadID INT PRIMARY KEY,
    CrimeHeadName VARCHAR(255) NOT NULL,
    SeqID INT NOT NULL,
    CrimeHeadID INT NOT NULL,
    CONSTRAINT FK_CrimeSubHead_CrimeHead FOREIGN KEY (CrimeHeadID) REFERENCES CrimeHead (CrimeHeadID),
    CONSTRAINT UQ_CrimeSubHead_Head_SubHead UNIQUE (CrimeHeadID, CrimeSubHeadID)
);


-- ----------------------------------------------------------------------------
-- 2. Dependent Entity Tables
-- ----------------------------------------------------------------------------

-- Table: Unit
-- Stores organizational units (like Police Stations) and hierarchical structures.
CREATE TABLE Unit (
    UnitID INT PRIMARY KEY,
    UnitName VARCHAR(255) NOT NULL,
    ParentUnit INT, -- Self-referencing column
    NationalityID INT NOT NULL,
    Active BOOLEAN NOT NULL, -- In SQL Server, use BIT
    TypeID INT NOT NULL,
    StateID INT NOT NULL,
    DistrictID INT NOT NULL,
    CONSTRAINT FK_Unit_ParentUnit FOREIGN KEY (ParentUnit) REFERENCES Unit (UnitID),
    CONSTRAINT FK_Unit_UnitType FOREIGN KEY (TypeID) REFERENCES UnitType (UnitTypeID),
    CONSTRAINT FK_Unit_State FOREIGN KEY (StateID) REFERENCES State (StateID),
    CONSTRAINT FK_Unit_District FOREIGN KEY (DistrictID) REFERENCES District (DistrictID)
);

-- Table: Employee
-- Stores information on police personnel / employees.
CREATE TABLE Employee (
    EmployeeID INT PRIMARY KEY,
    KGID VARCHAR(50) NOT NULL,
    FirstName VARCHAR(100) NOT NULL,
    EmployeeDOB DATE NOT NULL,
    GenderID INT NOT NULL,
    BloodGroupID INT NOT NULL,
    PhysicallyChallenged BOOLEAN NOT NULL, -- In SQL Server, use BIT
    AppointmentDate DATE NOT NULL,
    DistrictID INT NOT NULL,
    UnitID INT NOT NULL,
    RankID INT NOT NULL,
    DesignationID INT NOT NULL,
    CONSTRAINT FK_Employee_District FOREIGN KEY (DistrictID) REFERENCES District (DistrictID),
    CONSTRAINT FK_Employee_Unit FOREIGN KEY (UnitID) REFERENCES Unit (UnitID),
    CONSTRAINT FK_Employee_Rank FOREIGN KEY (RankID) REFERENCES Rank (RankID),
    CONSTRAINT FK_Employee_Designation FOREIGN KEY (DesignationID) REFERENCES Designation (DesignationID),
    CONSTRAINT FK_Employee_Gender FOREIGN KEY (GenderID) REFERENCES GenderMaster (GenderID),
    CONSTRAINT FK_Employee_BloodGroup FOREIGN KEY (BloodGroupID) REFERENCES BloodGroupMaster (BloodGroupID)
);


-- ----------------------------------------------------------------------------
-- 3. Transactional Core Tables
-- ----------------------------------------------------------------------------

-- Table: CaseMaster
-- Central transaction table representing an FIR/Case.
CREATE TABLE CaseMaster (
    CaseMasterID INT PRIMARY KEY,
    CrimeNo VARCHAR(50) NOT NULL,
    CaseNo VARCHAR(50) NOT NULL,
    CrimeRegisteredDate DATE NOT NULL,
    PolicePersonID INT NOT NULL,
    PoliceStationID INT NOT NULL,
    CaseCategoryID INT NOT NULL,
    GravityOffenceID INT NOT NULL,
    CrimeMajorHeadID INT NOT NULL,
    CrimeMinorHeadID INT NOT NULL,
    CaseStatusID INT NOT NULL,
    CourtID INT NOT NULL,
    CONSTRAINT FK_CaseMaster_Employee FOREIGN KEY (PolicePersonID) REFERENCES Employee (EmployeeID),
    CONSTRAINT FK_CaseMaster_Unit FOREIGN KEY (PoliceStationID) REFERENCES Unit (UnitID),
    CONSTRAINT FK_CaseMaster_CaseCategory FOREIGN KEY (CaseCategoryID) REFERENCES CaseCategory (CaseCategoryID),
    CONSTRAINT FK_CaseMaster_GravityOffence FOREIGN KEY (GravityOffenceID) REFERENCES GravityOffence (GravityOffenceID),
    CONSTRAINT FK_CaseMaster_CrimeHead_SubHead FOREIGN KEY (CrimeMajorHeadID, CrimeMinorHeadID) REFERENCES CrimeSubHead (CrimeHeadID, CrimeSubHeadID),
    CONSTRAINT FK_CaseMaster_CaseStatusMaster FOREIGN KEY (CaseStatusID) REFERENCES CaseStatusMaster (CaseStatusID),
    CONSTRAINT FK_CaseMaster_Court FOREIGN KEY (CourtID) REFERENCES Court (CourtID)
);

-- Table: Inv_OccuranceTime
-- 1-to-1 details linking to CaseMaster with temporal and geographical info.
CREATE TABLE Inv_OccuranceTime (
    CaseMasterID INT PRIMARY KEY, -- Serves as both PK and FK for 1-to-1 mapping
    IncidentFromDate TIMESTAMP NOT NULL, -- In SQL Server, use DATETIME
    IncidentToDate TIMESTAMP NOT NULL,   -- In SQL Server, use DATETIME
    InfoReceivedPSDate TIMESTAMP NOT NULL, -- In SQL Server, use DATETIME
    latitude DECIMAL(9, 6) NOT NULL,
    longitude DECIMAL(9, 6) NOT NULL,
    BriefFacts TEXT NOT NULL, -- In SQL Server, use NVARCHAR(MAX)
    CONSTRAINT FK_Inv_OccuranceTime_CaseMaster FOREIGN KEY (CaseMasterID) REFERENCES CaseMaster (CaseMasterID)
);

-- Table: ChargesheetDetails
-- Charge sheet metadata linked to a case and an officer.
CREATE TABLE ChargesheetDetails (
    CSID INT PRIMARY KEY,
    csdate TIMESTAMP NOT NULL, -- In SQL Server, use DATETIME
    cstype CHAR(1) NOT NULL,
    CaseMasterID INT NOT NULL,
    PolicePersonID INT NOT NULL,
    CONSTRAINT FK_ChargesheetDetails_CaseMaster FOREIGN KEY (CaseMasterID) REFERENCES CaseMaster (CaseMasterID),
    CONSTRAINT FK_ChargesheetDetails_Employee FOREIGN KEY (PolicePersonID) REFERENCES Employee (EmployeeID)
);

-- Table: ComplainantDetails
-- Details about complainants for a case.
CREATE TABLE ComplainantDetails (
    ComplainantID INT PRIMARY KEY,
    ComplainantName VARCHAR(255) NOT NULL,
    AgeYear INT NOT NULL,
    GenderID INT NOT NULL,
    CaseMasterID INT NOT NULL,
    OccupationID INT NOT NULL,
    ReligionID INT NOT NULL,
    CasteID INT NOT NULL,
    CONSTRAINT FK_ComplainantDetails_CaseMaster FOREIGN KEY (CaseMasterID) REFERENCES CaseMaster (CaseMasterID),
    CONSTRAINT FK_ComplainantDetails_OccupationMaster FOREIGN KEY (OccupationID) REFERENCES OccupationMaster (OccupationID),
    CONSTRAINT FK_ComplainantDetails_Gender FOREIGN KEY (GenderID) REFERENCES GenderMaster (GenderID),
    CONSTRAINT FK_ComplainantDetails_ReligionMaster FOREIGN KEY (ReligionID) REFERENCES ReligionMaster (ReligionID),
    CONSTRAINT FK_ComplainantDetails_CasteMaster FOREIGN KEY (CasteID) REFERENCES CasteMaster (caste_master_id)
);

-- Table: Victim
-- Details about victims involved in a case.
CREATE TABLE Victim (
    VictimMasterID INT PRIMARY KEY,
    VictimName VARCHAR(255) NOT NULL,
    AgeYear INT NOT NULL,
    GenderID INT NOT NULL,
    VictimPolice VARCHAR(100) NOT NULL,
    CaseMasterID INT NOT NULL,
    CONSTRAINT FK_Victim_CaseMaster FOREIGN KEY (CaseMasterID) REFERENCES CaseMaster (CaseMasterID),
    CONSTRAINT FK_Victim_Gender FOREIGN KEY (GenderID) REFERENCES GenderMaster (GenderID)
);

-- Table: Accused
-- Details about accused persons in a case.
CREATE TABLE Accused (
    AccusedMasterID INT PRIMARY KEY,
    AccusedName VARCHAR(255) NOT NULL,
    AgeYear INT NOT NULL,
    GenderID INT NOT NULL,
    PersonID VARCHAR(50) NOT NULL,
    CaseMasterID INT NOT NULL,
    CONSTRAINT FK_Accused_CaseMaster FOREIGN KEY (CaseMasterID) REFERENCES CaseMaster (CaseMasterID),
    CONSTRAINT FK_Accused_Gender FOREIGN KEY (GenderID) REFERENCES GenderMaster (GenderID)
);

-- Table: ArrestSurrender
-- Captures the arrest/surrender transactions.
CREATE TABLE ArrestSurrender (
    ArrestSurrenderID INT PRIMARY KEY,
    ArrestSurrenderTypeID INT NOT NULL,
    ArrestSurrenderDate DATE NOT NULL,
    IsAccused BOOLEAN NOT NULL, -- In SQL Server, use BIT
    IsComplainantAccused BOOLEAN NOT NULL, -- In SQL Server, use BIT
    CaseMasterID INT NOT NULL,
    ArrestSurrenderStateId INT NOT NULL,
    ArrestSurrenderDistrictId INT NOT NULL,
    PoliceStationID INT NOT NULL,
    IOID INT NOT NULL,
    CourtID INT NOT NULL,
    CONSTRAINT FK_ArrestSurrender_CaseMaster FOREIGN KEY (CaseMasterID) REFERENCES CaseMaster (CaseMasterID),
    CONSTRAINT FK_ArrestSurrender_State FOREIGN KEY (ArrestSurrenderStateId) REFERENCES State (StateID),
    CONSTRAINT FK_ArrestSurrender_District FOREIGN KEY (ArrestSurrenderDistrictId) REFERENCES District (DistrictID),
    CONSTRAINT FK_ArrestSurrender_Unit FOREIGN KEY (PoliceStationID) REFERENCES Unit (UnitID),
    CONSTRAINT FK_ArrestSurrender_Employee FOREIGN KEY (IOID) REFERENCES Employee (EmployeeID),
    CONSTRAINT FK_ArrestSurrender_Court FOREIGN KEY (CourtID) REFERENCES Court (CourtID)
);


-- ----------------------------------------------------------------------------
-- 4. Junction & Association Tables
-- ----------------------------------------------------------------------------

-- Table: ActSectionAssociation
-- Links cases to multiple Acts and Sections.
-- Composite FK constraints ensure that the Act and Section referenced are a valid pair in Section.
CREATE TABLE ActSectionAssociation (
    ActOrderID INT NOT NULL,
    SectionOrderID INT NOT NULL,
    CaseMasterID INT NOT NULL,
    ActID VARCHAR(50) NOT NULL,
    SectionID VARCHAR(50) NOT NULL,
    PRIMARY KEY (CaseMasterID, ActID, SectionID),
    CONSTRAINT FK_ActSectionAssociation_CaseMaster FOREIGN KEY (CaseMasterID) REFERENCES CaseMaster (CaseMasterID),
    CONSTRAINT FK_ActSectionAssociation_Act FOREIGN KEY (ActID) REFERENCES Act (ActCode),
    CONSTRAINT FK_ActSectionAssociation_Section FOREIGN KEY (ActID, SectionID) REFERENCES Section (ActCode, SectionCode)
);

-- Table: CrimeHeadActSection
-- Map associations between crime heads and specific sections of Acts.
CREATE TABLE CrimeHeadActSection (
    CrimeHeadID INT NOT NULL,
    ActCode VARCHAR(50) NOT NULL,
    SectionCode VARCHAR(50) NOT NULL,
    PRIMARY KEY (CrimeHeadID, ActCode, SectionCode),
    CONSTRAINT FK_CrimeHeadActSection_CrimeHead FOREIGN KEY (CrimeHeadID) REFERENCES CrimeHead (CrimeHeadID),
    CONSTRAINT FK_CrimeHeadActSection_Act FOREIGN KEY (ActCode) REFERENCES Act (ActCode),
    CONSTRAINT FK_CrimeHeadActSection_Section FOREIGN KEY (ActCode, SectionCode) REFERENCES Section (ActCode, SectionCode)
);

-- Table: inv_arrestsurrenderaccused
-- Junction table linking multiple accused individuals to a single arrest/surrender event.
CREATE TABLE inv_arrestsurrenderaccused (
    ArrestSurrenderID INT NOT NULL,
    AccusedMasterID INT NOT NULL,
    PRIMARY KEY (ArrestSurrenderID, AccusedMasterID),
    CONSTRAINT FK_inv_asa_ArrestSurrender FOREIGN KEY (ArrestSurrenderID) REFERENCES ArrestSurrender (ArrestSurrenderID),
    CONSTRAINT FK_inv_asa_Accused FOREIGN KEY (AccusedMasterID) REFERENCES Accused (AccusedMasterID)
);

-- ----------------------------------------------------------------------------
-- 5. Performance Indexes
-- ----------------------------------------------------------------------------
CREATE INDEX idx_case_policestation ON CaseMaster(PoliceStationID);
CREATE INDEX idx_case_policeperson ON CaseMaster(PolicePersonID);
CREATE INDEX idx_case_category ON CaseMaster(CaseCategoryID);
CREATE INDEX idx_case_crimemajorhead ON CaseMaster(CrimeMajorHeadID);
