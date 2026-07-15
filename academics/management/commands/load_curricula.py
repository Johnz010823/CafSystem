from decimal import Decimal
from django.core.management.base import BaseCommand
from academics.models import Program, ProspectusItem, Student, Grade

# (year_level, semester, order, code, title, units, hours, prereq)
BSF_CURRICULUM = [
    (1, "1", 1, "GE 1", "Understanding the Self", 3, 3, ""),
    (1, "1", 2, "GE 3", "Contemporary World", 3, 3, ""),
    (1, "1", 3, "GE 4", "Mathematics in the Modern World", 3, 3, ""),
    (1, "1", 4, "GE 11", "Gender and Society", 3, 3, ""),
    (1, "1", 5, "FRSTRY 100", "Introduction to Forestry", 3, 3, ""),
    (1, "1", 6, "NSTP 1", "National Service Training Program 1", 3, 3, ""),
    (1, "1", 7, "PATHFit 1", "Movement Competency Training", 2, 2, ""),
    (1, "2", 1, "GE 5", "Purposive Communication", 3, 3, ""),
    (1, "2", 2, "GE 6", "Art Appreciation", 3, 3, ""),
    (1, "2", 3, "GE 10", "Environmental Science", 3, 3, ""),
    (1, "2", 4, "FRSTRY 101", "Forest Ecology", 3, 3, ""),
    (1, "2", 5, "GE 2", "Reading in Philippine History", 3, 3, ""),
    (1, "2", 6, "NSTP 2", "National Service Training Program 2", 3, 3, "NSTP 1"),
    (1, "2", 7, "PATHFIT 2", "Exercise-based Fitness Activities", 2, 2, "PATHFit 1"),
    (2, "1", 1, "GE 7", "Science, Technology and Society", 3, 3, ""),
    (2, "1", 2, "GE 8", "Ethics", 3, 3, ""),
    (2, "1", 3, "FRSTRY 200", "Morphology, Taxonomy & Dendrology", 5, 8, "2nd Year Standing"),
    (2, "1", 4, "FRSTRY 201", "Ecotourism & Outdoor Recreation Mgt.", 3, 5, "2nd Year Standing"),
    (2, "1", 5, "FRSTRY 202", "Tree Physiology", 3, 5, "2nd Year Standing"),
    (2, "1", 6, "FRSTRY 203", "Properties and Utilization of Wood Products", 3, 5, "2nd Year Standing"),
    (2, "1", 7, "PATHFIT 3", "Dance (Folk)", 2, 2, "PATHFit 2"),
    (2, "2", 1, "FRSTRY 204", "Wood Structure and Identification", 3, 5, "2nd Year Standing"),
    (2, "2", 2, "FRSTRY 205", "Forest Surveying and Engineering", 4, 8, "2nd Year Standing"),
    (2, "2", 3, "FRSTRY 206", "Geology and Forest Soils", 3, 5, "2nd Year Standing"),
    (2, "2", 4, "FRSTRY 207", "Forestry Statistics and Measurements", 4, 8, "2nd Year Standing"),
    (2, "2", 5, "FRSTRY 208", "Geospatial Methods on Forestry", 3, 5, "2nd Year Standing"),
    (2, "2", 6, "PATHFIT 4", "Dance (Contemporary)", 2, 2, "PATHFit 2"),
    (2, "SUM", 1, "FRSTRY 306-A", "Practicum (OJT)", 3, 240, "Passed all 1st-2nd Yr Major Subjects"),
    (3, "1", 1, "GE 9", "Life and Works of Rizal", 3, 3, ""),
    (3, "1", 2, "FRSTRY 300", "Forest Health & Protection", 4, 8, "3rd Year Standing"),
    (3, "1", 3, "FRSTRY 301", "Silviculture 1 - Forest Nurseries and Plantation Development", 3, 5, "3rd Year Standing"),
    (3, "1", 4, "FRSTRY 302", "Social Forestry and Community-Based Natural Resources Mgt.", 3, 5, "3rd Year Standing"),
    (3, "1", 5, "FRSTRY 303", "Forest Resource Economics", 3, 5, "3rd Year Standing"),
    (3, "1", 6, "FRSTRY 304", "Urban Forestry & Landscaping", 3, 5, "3rd Year Standing"),
    (3, "1", 7, "FRSTRY 305", "Problem Analysis & Research Methods", 3, 3, "3rd Year Standing"),
    (3, "2", 1, "FRSTRY 306", "Silviculture 2 - Silvicultural Systems", 3, 5, "3rd Year Standing"),
    (3, "2", 2, "FRSTRY 307", "Protected Area Management", 3, 3, "3rd Year Standing"),
    (3, "2", 3, "FRSTRY 308", "Tropical Forestry & Climate Change", 3, 5, "3rd Year Standing"),
    (3, "2", 4, "FRSTRY 309", "Forest Governance & Policy", 3, 6, "3rd Year Standing"),
    (3, "2", 5, "FRSTRY 310", "Integrated Forest Resource Management", 3, 3, "3rd Year Standing"),
    (3, "2", 6, "FRSTRY 311", "Forest Enterprise Development & Management", 3, 5, "3rd Year Standing"),
    (3, "2", 7, "FRSTRY 312", "Thesis 1", 3, 5, ""),
    (3, "SUM", 1, "FRSTRY 306-B", "Practicum (OJT)", 6, 360, "Passed all 1st-3rd Yr Major Subjects"),
    (4, "1", 1, "GE 12", "Philippine Popular Culture", 3, 3, ""),
    (4, "1", 2, "FRSTRY 401", "Forest Wildlife & Biodiversity Conservation", 3, 5, "4th Year Standing"),
    (4, "1", 3, "FRSTRY 402", "Properties & Utilization of Non-Wood Products", 3, 5, "4th Year Standing"),
    (4, "1", 4, "FRSTRY 403", "Forest Laws & Regulations", 3, 3, "4th Year Standing"),
    (4, "1", 5, "FRSTRY 404", "Watershed Management", 3, 5, "4th Year Standing"),
    (4, "1", 6, "FRSTRY 405", "Forest Ecosystem Resource Accounting & Valuation", 4, 8, "4th Year Standing"),
    (4, "1", 7, "FRSTRY 406", "Thesis 2", 3, 5, "4th Year Standing"),
    (4, "1", 8, "FRSTRY 412", "Competency Assessment", 3, 3, "4th Year Standing"),
    (4, "2", 1, "FRSTRY 407", "Agroforestry and Sustainable Upland Development", 3, 5, "4th Year Standing"),
    (4, "2", 2, "FRSTRY 408", "Production Management in Forest Based Industries", 3, 3, "4th Year Standing"),
    (4, "2", 3, "FRSTRY 409", "Forestry Extension, Communication and Knowledge Mgt.", 3, 5, "4th Year Standing"),
    (4, "2", 4, "FRSTRY 410", "Forest Genetics and Tree Improvement", 3, 5, "4th Year Standing"),
    (4, "2", 5, "FRSTRY 411", "Restoration of Degraded Ecosystem", 3, 3, "4th Year Standing"),
    (4, "2", 6, "FRSTRY 412-B", "Competency Assessment 2", 3, 3, "4th Year Standing"),
    (4, "2", 7, "FRSTRY 413", "Environmental Impact Assessment", 2, 5, "4th Year Standing"),
]

BSA_AGRO_CURRICULUM = [
    (1, "1", 1, "GE 1", "Understanding the Self", 3, 3, ""),
    (1, "1", 2, "AGRI 101", "Introduction to Agriculture", 3, 3, ""),
    (1, "1", 3, "AGRI 102", "Principles of Soil Science", 3, 5, ""),
    (1, "1", 4, "AGRI 103", "Principles of Crop Protection", 3, 5, ""),
    (1, "1", 5, "AGRI 104", "Introduction to Animal Science", 3, 5, ""),
    (1, "1", 6, "AGRI 105", "Principles of Crop Production", 3, 5, ""),
    (1, "1", 7, "PATHFIT 1", "Movement Competency Training", 2, 2, ""),
    (1, "1", 8, "NSTP 1", "National Service Training Program 1", 3, 3, ""),
    (1, "2", 1, "GE 8", "Ethics", 3, 3, ""),
    (1, "2", 2, "AGRI 106", "Practices of Crop Science and Management", 3, 5, "AGRI 105"),
    (1, "2", 3, "AGRI 107", "Approaches & Practices in Pest Management", 3, 5, "AGRI 103"),
    (1, "2", 4, "AGRI 108", "Soil Fertility, Conservation and Management", 3, 5, "AGRI 102"),
    (1, "2", 5, "AGRI 109", "Introduction to Livestock and Poultry Production", 3, 5, "AGRI 104"),
    (1, "2", 6, "AGRI 110", "Introduction to Organic Agriculture", 3, 5, ""),
    (1, "2", 7, "PATHFIT 2", "Exercise-based Fitness Activities", 2, 2, "PATHFit 1"),
    (1, "2", 8, "NSTP 2", "National Service Training Program 2", 3, 3, "NSTP 1"),
    (2, "1", 1, "GE 4", "Mathematics in the Modern World", 3, 3, ""),
    (2, "1", 2, "GE 2", "Readings in Philippine History", 3, 3, ""),
    (2, "1", 3, "AGRI 201", "Introduction to Agricultural Commodity Systems", 3, 3, ""),
    (2, "1", 4, "AGRI 202", "Principles of Genetics", 3, 5, ""),
    (2, "1", 5, "AGRI 203", "General Biochemistry", 3, 5, ""),
    (2, "1", 6, "AGRI 204", "Principles of Agricultural Extension and Communication", 3, 3, ""),
    (2, "1", 7, "PATHFIT 3", "Dance (Folk)", 2, 2, "PATHFit 2"),
    (2, "2", 1, "GE 10", "Environmental Science", 3, 3, ""),
    (2, "2", 2, "AGRI 205", "Principles of Agricultural Economics and Marketing", 3, 3, ""),
    (2, "2", 3, "AG 206", "Organic Chemistry", 3, 5, ""),
    (2, "2", 4, "AG 207", "Methods of Agricultural Research", 3, 3, ""),
    (2, "2", 5, "AG 208", "Basic Farm Machineries, Mechanization and Water Mgt.", 3, 5, ""),
    (2, "2", 6, "AGRON Elect 1", "Fundamentals of GIS and Remote Sensing", 3, 5, ""),
    (2, "2", 7, "PATHFIT 4", "Dance (Contemporary)", 2, 2, "PATHFit 3"),
    (2, "SUM", 1, "AGRI 300", "Practicum for Skills Development", 3, 0, "Passed all 1st-2nd Yr Major Subjects"),
    (3, "1", 1, "GE 5", "Purposive Communication", 3, 3, ""),
    (3, "1", 2, "GE 7", "Science, Technology and Society", 3, 3, ""),
    (3, "1", 3, "AGRI 301", "Agricultural Biotechnology", 3, 5, ""),
    (3, "1", 4, "AGRI 302", "Seminar", 3, 3, ""),
    (3, "1", 5, "AGRI 303", "Thesis 1 (Outline)", 2, 2, "AGRI 107"),
    (3, "1", 6, "AGRO 11", "Vegetable Crops Production", 3, 5, "AGRI 105, AGRI 106"),
    (3, "1", 7, "AGRO 2", "Plant Breeding", 3, 5, "AGRI 202"),
    (3, "2", 1, "GE 11", "Gender & Society", 3, 3, ""),
    (3, "2", 2, "GE 3", "The Contemporary World", 3, 3, ""),
    (3, "2", 3, "GE 6", "Art Appreciation", 3, 3, ""),
    (3, "2", 4, "AGRI 304", "Principles of Agricultural Entrepreneurship and Enterprise Dev.", 3, 3, ""),
    (3, "2", 5, "AGRI 305", "Thesis 2 (Experimental)", 2, 8, "AGRI 303"),
    (3, "2", 6, "AGRO 3", "Perennial and Industrial Crop Production", 3, 5, "AGRI 105, AGRI 106"),
    (3, "2", 7, "AGRO 4", "Farming Systems", 3, 5, ""),
    (3, "SUM", 1, "AGRI 400", "Apprenticeship/OJT (Industry Exposure) - 240 hrs", 3, 240, "Passed all 1st-3rd Yr Major Subjects"),
]

BSA_ANSCI_CURRICULUM = [
    (1, "1", 1, "GE 1", "Understanding the Self", 3, 3, ""),
    (1, "1", 2, "AGRI 101", "Introduction to Agriculture", 3, 3, ""),
    (1, "1", 3, "AGRI 102", "Principles of Soil Science", 3, 5, ""),
    (1, "1", 4, "AGRI 103", "Principles of Crop Protection", 3, 5, ""),
    (1, "1", 5, "AGRI 104", "Introduction to Animal Science", 3, 5, ""),
    (1, "1", 6, "AGRI 105", "Principles of Crop Production", 3, 5, ""),
    (1, "1", 7, "PATHFIT 1", "Movement Competency Training", 2, 2, ""),
    (1, "1", 8, "NSTP 1", "National Service Training Program 1", 3, 3, ""),
    (1, "2", 1, "GE 8", "Ethics", 3, 3, ""),
    (1, "2", 2, "AGRI 106", "Practices of Crop Science and Management", 3, 5, "AGRI 105"),
    (1, "2", 3, "AGRI 107", "Approaches and Practices in Pest Management", 3, 5, "AGRI 103"),
    (1, "2", 4, "AGRI 108", "Soil Fertility, Conservation and Management", 3, 5, "AGRI 102"),
    (1, "2", 5, "AGRI 109", "Introduction to Livestock and Poultry Production", 3, 5, "AGRI 104"),
    (1, "2", 6, "AGRI 110", "Introduction to Organic Agriculture", 3, 5, ""),
    (1, "2", 7, "PATHFIT 2", "Exercise-based Fitness Activities", 2, 2, "PATHFit 1"),
    (1, "2", 8, "NSTP2", "National Service Training Program 2", 3, 3, "NSTP 1"),
    (2, "1", 1, "GE 4", "Mathematics in the Modern World", 3, 3, ""),
    (2, "1", 2, "GE 2", "Readings in Philippine History", 3, 3, ""),
    (2, "1", 3, "AGRI 201", "Introduction to Agricultural Commodity System", 3, 3, ""),
    (2, "1", 4, "AGRI 202", "Principles of Genetics", 3, 5, ""),
    (2, "1", 5, "AGRI 203", "General Biochemistry", 3, 5, ""),
    (2, "1", 6, "AGRI 204", "Principles of Agricultural Extension and Communication", 3, 3, ""),
    (2, "1", 7, "PATHFIT 3", "Dance, Sports, Martial Arts, Group Exercise, Outdoor & Adventure Act.", 2, 2, "PATHFit 2"),
    (2, "2", 1, "GE 10", "Environmental Science", 3, 3, ""),
    (2, "2", 2, "AGRI 205", "Principles of Agricultural Economics and Marketing", 3, 3, ""),
    (2, "2", 3, "AGRI 206", "Organic Chemistry", 3, 5, ""),
    (2, "2", 4, "AGRI 207", "Method of Agricultural Research", 3, 3, ""),
    (2, "2", 5, "AGRI 208", "Basic Farm Machineries, Mechanization and Water Mgt.", 3, 5, ""),
    (2, "2", 6, "AGRON Elect 1", "Fundamentals of GIS and Remote Sensing", 3, 5, ""),
    (2, "2", 7, "PATHFIT 4", "Dance, Sports, Martial Arts, Group Exercise, Outdoor & Adventure Act.", 2, 2, "PATHFit 3"),
    (2, "SUM", 1, "AGRI 300", "Practicum for Skills Development", 3, 0, "Passed all 1st-2nd Yr Major Subjects"),
    (3, "1", 1, "GE 5", "Purposive Communication", 3, 3, ""),
    (3, "1", 2, "GE 7", "Science, Technology and Society", 3, 3, ""),
    (3, "1", 3, "AGRI 301", "Agricultural Biotechnology", 3, 5, ""),
    (3, "1", 4, "AGRI 302", "Seminar", 3, 3, ""),
    (3, "1", 5, "AGRI 303", "Thesis 1 (Outline)", 2, 2, "AGRI 207"),
    (3, "1", 6, "ANSCI 1", "Anatomy and Physiology of Farm Animals", 3, 5, "AGRI 104"),
    (3, "1", 7, "ANSCI 2", "Animal Breeding", 3, 5, "AGRI 202"),
    (3, "2", 1, "GE 11", "Gender & Society", 3, 3, ""),
    (3, "2", 2, "GE 3", "The Contemporary World", 3, 3, ""),
    (3, "2", 3, "GE 6", "Art Appreciation", 3, 3, ""),
    (3, "2", 4, "AGRI 304", "Introduction to Entrepreneurship and Enterprise Development", 3, 3, ""),
    (3, "2", 5, "AGRI 305", "Thesis 2 (Experimental)", 2, 8, "AGRI 303"),
    (3, "2", 6, "ANSCI 3", "Poultry Production", 3, 5, "AGRI 109"),
    (3, "2", 7, "ANSCI 4", "Swine Production", 3, 5, "AGRI 109"),
    (3, "SUM", 1, "AGRI 400", "Apprenticeship/OJT (Industry Exposure) - 240 hrs", 3, 0, "Passed all 1st-3rd Yr Major Subjects"),
    (4, "1", 1, "GE 9", "Life and Works of Rizal", 3, 3, ""),
    (4, "1", 2, "AGRI 401", "Beneficial Arthropods & Micro-Organism", 3, 3, ""),
    (4, "1", 3, "AGRI 402", "Thesis 3 (Manuscript and Defense)", 2, 2, "AGRI 303, AGRI 305"),
    (4, "1", 4, "ANSCI 5", "Ruminant Production", 3, 5, "AGRI 109"),
    (4, "1", 5, "ANSCI 6", "Animal Health and Farm Sanitation", 3, 5, ""),
    (4, "1", 6, "ANSCI 7", "Animal Nutrition", 3, 5, ""),
    (4, "1", 7, "ANSCI Elect 2", "Competency Assessment", 3, 3, ""),
    (4, "2", 1, "GE 12", "Philippine Popular Culture", 3, 3, ""),
    (4, "2", 2, "AGRI 403", "Introduction to Agricultural Policy and Development", 3, 3, ""),
    (4, "2", 3, "AGRI 404", "General Physiology and Toxicology", 3, 5, ""),
    (4, "2", 4, "ANSCI Elect 3", "Competency Assessment", 3, 3, ""),
    (4, "2", 5, "ANSCI 8", "Slaughter of Animals and Animal Product Processing", 3, 5, ""),
    (4, "2", 6, "ANSCI 9", "Climatology and Animal Behavior", 3, 5, ""),
]

PROGRAMS = [
    {
        "code": "BSF",
        "name": "Bachelor of Science in Forestry",
        "department": "College of Forestry",
        "effective_school_year": "2026-2027",
        "max_year_level": 4,
        "curriculum": BSF_CURRICULUM,
    },
    {
        "code": "BSA-AGRO",
        "name": "Bachelor of Science in Agriculture - Agronomy",
        "department": "College of Agriculture",
        "effective_school_year": "2026-2027",
        "max_year_level": 3,
        "curriculum": BSA_AGRO_CURRICULUM,
    },
    {
        "code": "BSA-ANSCI",
        "name": "Bachelor of Science in Agriculture - Animal Science",
        "department": "College of Agriculture",
        "effective_school_year": "2026-2027",
        "max_year_level": 4,
        "curriculum": BSA_ANSCI_CURRICULUM,
    },
]


class Command(BaseCommand):
    help = "Loads the BSF, BSA-Agronomy and BSA-Animal Science prospectuses, plus optional demo students."

    def add_arguments(self, parser):
        parser.add_argument("--with-demo-students", action="store_true",
                             help="Also create a few sample students with grades to showcase auto-progression.")

    def handle(self, *args, **options):
        for prog_data in PROGRAMS:
            program, created = Program.objects.update_or_create(
                code=prog_data["code"],
                defaults={
                    "name": prog_data["name"],
                    "department": prog_data["department"],
                    "effective_school_year": prog_data["effective_school_year"],
                    "max_year_level": prog_data["max_year_level"],
                },
            )
            program.prospectus_items.all().delete()
            items = [
                ProspectusItem(
                    program=program, year_level=yl, semester=sem, order=order,
                    subject_code=code, subject_title=title,
                    units=Decimal(str(units)), hours=Decimal(str(hours)), prerequisite=prereq,
                )
                for (yl, sem, order, code, title, units, hours, prereq) in prog_data["curriculum"]
            ]
            ProspectusItem.objects.bulk_create(items)
            verb = "Created" if created else "Updated"
            self.stdout.write(self.style.SUCCESS(f"{verb} {program.code}: {len(items)} prospectus items loaded."))

        if options["with_demo_students"]:
            self._load_demo_students()

    def _load_demo_students(self):
        bsf = Program.objects.get(code="BSF")
        agro = Program.objects.get(code="BSA-AGRO")

        student1, _ = Student.objects.update_or_create(
            student_id="2026-00001",
            defaults=dict(
                first_name="Maria", middle_name="Santos", last_name="Reyes",
                program=bsf, curriculum_year="2026-2027", admission_year="2026",
                year_level=1, section="A", academic_year="2026-2027",
                adviser="Prof. J. Dela Cruz", status="ACTIVE",
            ),
        )
        # Pass every 1st year subject to demonstrate auto-progression to Year 2
        for item in bsf.prospectus_items.filter(year_level=1):
            Grade.objects.update_or_create(
                student=student1, prospectus_item=item,
                defaults={"grade_value": Decimal("1.75"), "school_year": "2026-2027", "remarks": "PASSED"},
            )

        student2, _ = Student.objects.update_or_create(
            student_id="2026-00002",
            defaults=dict(
                first_name="Juan", middle_name="Ponce", last_name="Bautista",
                program=agro, curriculum_year="2026-2027", admission_year="2026",
                year_level=1, section="B", academic_year="2026-2027",
                adviser="Prof. A. Ramos", status="ACTIVE",
            ),
        )
        # Leave one failed subject to show the student staying at year 1
        year1_items = list(agro.prospectus_items.filter(year_level=1))
        for i, item in enumerate(year1_items):
            grade = Decimal("5.00") if i == len(year1_items) - 1 else Decimal("2.00")
            Grade.objects.update_or_create(
                student=student2, prospectus_item=item,
                defaults={"grade_value": grade, "school_year": "2026-2027",
                          "remarks": "FAILED" if grade == Decimal("5.00") else "PASSED"},
            )

        self.stdout.write(self.style.SUCCESS(
            "Demo students created: 2026-00001 (auto-advanced to Year 2), 2026-00002 (retained in Year 1)."
        ))
