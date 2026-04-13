"""TEST READ
Test read actions (get one, list)
"""

# # Installed # #
from fastapi import status as statuscode

# # Package # #
from .base import BaseTest
from .utils import *


class TestGet(BaseTest):
    def test_get_existing_person(self):
        """Having an existing person, get it.
        Should return the person"""
        person = get_existing_person()

        response = self.get_person(person.person_id)
        assert response.json() == person.dict()

    def test_get_nonexisting_person(self):
        """Get a person that does not exist.
        Should return not found 404 error and the identifier"""
        person_id = get_uuid()

        response = self.get_person(person_id, statuscode=statuscode.HTTP_404_NOT_FOUND)
        assert response.json()["identifier"] == person_id


class TestList(BaseTest):
    def test_list_people(self):
        """Having multiple persons, list all of them.
        Should return all of them in paginated response"""
        people = [get_existing_person() for _ in range(4)]

        response = self.list_people()
        response_data = response.json()
        assert response_data["page"] == 1
        assert response_data["per_page"] == 20
        assert response_data["total"] == 4
        assert response_data["total_pages"] == 1
        assert response_data["data"] == [p.dict() for p in people]

    def test_list_people_pagination(self):
        """Test pagination functionality"""
        people = [get_existing_person() for _ in range(5)]

        # Test first page with 2 items per page
        response = self.list_people(params={"page": 1, "per_page": 2})
        response_data = response.json()
        assert response_data["page"] == 1
        assert response_data["per_page"] == 2
        assert response_data["total"] == 5
        assert response_data["total_pages"] == 3
        assert len(response_data["data"]) == 2

        # Test second page
        response = self.list_people(params={"page": 2, "per_page": 2})
        response_data = response.json()
        assert response_data["page"] == 2
        assert len(response_data["data"]) == 2

        # Test third page (last page)
        response = self.list_people(params={"page": 3, "per_page": 2})
        response_data = response.json()
        assert response_data["page"] == 3
        assert len(response_data["data"]) == 1

    def test_list_people_filter_by_name(self):
        """Test filtering by name"""
        # Create people with different names
        person1 = get_existing_person(name="John Smith")
        person2 = get_existing_person(name="Jane Doe")
        person3 = get_existing_person(name="Johnny Appleseed")

        # Test exact name match (case-insensitive)
        response = self.list_people(params={"name": "john"})
        response_data = response.json()
        assert response_data["total"] == 2
        assert len(response_data["data"]) == 2
        names = [p["name"] for p in response_data["data"]]
        assert "John Smith" in names
        assert "Johnny Appleseed" in names

        # Test partial name match
        response = self.list_people(params={"name": "doe"})
        response_data = response.json()
        assert response_data["total"] == 1
        assert response_data["data"][0]["name"] == "Jane Doe"

    def test_list_people_invalid_parameters(self):
        """Test that invalid parameters return meaningful errors"""
        # Test invalid page number
        response = self.list_people(params={"page": -1}, statuscode=422)
        assert "Invalid query parameters" in response.json()["message"]

        # Test invalid per_page
        response = self.list_people(params={"per_page": 0}, statuscode=422)
        assert "Invalid query parameters" in response.json()["message"]

        # Test invalid age range (min_age > max_age)
        response = self.list_people(params={"min_age": 30, "max_age": 20}, statuscode=422)
        assert "Invalid query parameters" in response.json()["message"]
