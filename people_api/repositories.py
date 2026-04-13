"""REPOSITORIES
Methods to interact with the database
"""

# # Native # #
from datetime import datetime, date
from dateutil.relativedelta import relativedelta
from typing import Tuple, List

# # Package # #
from .models import *
from .exceptions import *
from .database import collection
from .utils import get_time, get_uuid

__all__ = ("PeopleRepository",)


class PeopleRepository:
    @staticmethod
    def get(person_id: str) -> PersonRead:
        """Retrieve a single Person by its unique id"""
        document = collection.find_one({"_id": person_id})
        if not document:
            raise PersonNotFoundException(person_id)
        return PersonRead(**document)

    @staticmethod
    def _build_query(query_params: PersonQuery) -> dict:
        """Build MongoDB query from PersonQuery parameters"""
        query = {}
        
        # Name filter (case-insensitive partial match)
        if query_params.name:
            query["name"] = {"$regex": query_params.name, "$options": "i"}
        
        # Age range filter
        today = date.today()
        if query_params.min_age is not None:
            # For min_age, birth date must be <= today - min_age years
            max_birth_date = today - relativedelta(years=query_params.min_age)
            query["birth"] = {"$lte": max_birth_date.isoformat()}
        
        if query_params.max_age is not None:
            # For max_age, birth date must be >= today - (max_age + 1) years
            # (to include people who are exactly max_age years old)
            min_birth_date = today - relativedelta(years=query_params.max_age + 1)
            if "birth" in query:
                query["birth"]["$gte"] = min_birth_date.isoformat()
            else:
                query["birth"] = {"$gte": min_birth_date.isoformat()}
        
        return query

    @staticmethod
    def list(query_params: PersonQuery = None) -> Tuple[List[PersonRead], int]:
        """Retrieve persons with optional filtering and pagination.
        Returns a tuple of (list of persons, total count)
        """
        if query_params is None:
            query_params = PersonQuery()
        
        query = PeopleRepository._build_query(query_params)
        
        # Get total count before pagination
        total_count = collection.count_documents(query)
        
        # Calculate skip and limit for pagination
        skip = (query_params.page - 1) * query_params.per_page
        limit = query_params.per_page
        
        # Execute query with pagination
        cursor = collection.find(query).skip(skip).limit(limit)
        
        return [PersonRead(**document) for document in cursor], total_count

    @staticmethod
    def create(create: PersonCreate) -> PersonRead:
        """Create a person and return its Read object"""
        document = create.dict()
        document["created"] = document["updated"] = get_time()
        document["_id"] = get_uuid()
        # The time and id could be inserted as a model's Field default factory,
        # but would require having another model for Repository only to implement it

        result = collection.insert_one(document)
        assert result.acknowledged

        return PeopleRepository.get(result.inserted_id)

    @staticmethod
    def update(person_id: str, update: PersonUpdate):
        """Update a person by giving only the fields to update"""
        document = update.dict()
        document["updated"] = get_time()

        result = collection.update_one({"_id": person_id}, {"$set": document})
        if not result.modified_count:
            raise PersonNotFoundException(identifier=person_id)

    @staticmethod
    def delete(person_id: str):
        """Delete a person given its unique id"""
        result = collection.delete_one({"_id": person_id})
        if not result.deleted_count:
            raise PersonNotFoundException(identifier=person_id)
