"""
Internal API - Group management endpoints.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from database.session import get_db
from database.models import UserGroup, Project
from repositories.user_group_repository import UserGroupRepository
from repositories.project_repository import ProjectRepository
from auth.key_validators import validate_project_key
from schemas.internal import GroupCreate, GroupResponse
import uuid

router = APIRouter(prefix="/api/internal/projects/{project_id}/groups", tags=["internal-groups"])


@router.post("", response_model=GroupResponse)
async def create_group(
    project_id: uuid.UUID,
    group_data: GroupCreate,
    project: Project = Depends(validate_project_key),
    db: AsyncSession = Depends(get_db)
):
    """
    Create group (requires project key).
    """
    # Verify project key matches project_id
    if project.ID != project_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Project ID mismatch"
        )

    group_repo = UserGroupRepository(db)

    group = await group_repo.create(
        project_id=project_id,
        name=group_data.name
    )

    return GroupResponse(
        ID=group.ID,
        project_id=group.project_id,
        name=group.name
    )


@router.get("", response_model=List[GroupResponse])
async def list_groups(
    project_id: uuid.UUID,
    project: Project = Depends(validate_project_key),
    db: AsyncSession = Depends(get_db)
):
    """
    Get list of groups (requires project key).
    """
    # Verify project key matches project_id
    if project.ID != project_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Project ID mismatch"
        )

    group_repo = UserGroupRepository(db)
    groups = await group_repo.get_by_project_id(project_id)

    return [
        GroupResponse(
            ID=group.ID,
            project_id=group.project_id,
            name=group.name
        )
        for group in groups
    ]


@router.get("/{group_id}", response_model=GroupResponse)
async def get_group(
    project_id: uuid.UUID,
    group_id: uuid.UUID,
    project: Project = Depends(validate_project_key),
    db: AsyncSession = Depends(get_db)
):
    """
    Get group information (requires project key).
    """
    # Verify project key matches project_id
    if project.ID != project_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Project ID mismatch"
        )

    group_repo = UserGroupRepository(db)
    group = await group_repo.get_by_id(group_id)

    if not group or group.project_id != project_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Group not found"
        )

    return GroupResponse(
        ID=group.ID,
        project_id=group.project_id,
        name=group.name
    )


@router.put("/{group_id}", response_model=GroupResponse)
async def update_group(
    project_id: uuid.UUID,
    group_id: uuid.UUID,
    group_data: GroupCreate,
    project: Project = Depends(validate_project_key),
    db: AsyncSession = Depends(get_db)
):
    """
    Update group (requires project key).
    """
    # Verify project key matches project_id
    if project.ID != project_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Project ID mismatch"
        )

    group_repo = UserGroupRepository(db)

    # Verify group exists in project
    group = await group_repo.get_by_id(group_id)
    if not group or group.project_id != project_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Group not found"
        )

    updated_group = await group_repo.update(group_id, name=group_data.name)

    if not updated_group:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Group not found"
        )

    return GroupResponse(
        ID=updated_group.ID,
        project_id=updated_group.project_id,
        name=updated_group.name
    )


@router.delete("/{group_id}")
async def delete_group(
    project_id: uuid.UUID,
    group_id: uuid.UUID,
    project: Project = Depends(validate_project_key),
    db: AsyncSession = Depends(get_db)
):
    """
    Delete group (requires project key).
    """
    # Verify project key matches project_id
    if project.ID != project_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Project ID mismatch"
        )

    group_repo = UserGroupRepository(db)

    # Verify group exists in project
    group = await group_repo.get_by_id(group_id)
    if not group or group.project_id != project_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Group not found"
        )

    success = await group_repo.delete(group_id)

    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Group not found"
        )

    return {"message": "Group deleted successfully"}


# User-group relationship management
@router.post("/{group_id}/users/{user_id}")
async def add_user_to_group(
    project_id: uuid.UUID,
    group_id: uuid.UUID,
    user_id: uuid.UUID,
    project: Project = Depends(validate_project_key),
    db: AsyncSession = Depends(get_db)
):
    """
    Add user to group (requires project key).
    """
    # Verify project key matches project_id
    if project.ID != project_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Project ID mismatch"
        )

    from repositories.user_to_user_group_repository import UserToUserGroupRepository
    group_repo = UserGroupRepository(db)
    user_to_group_repo = UserToUserGroupRepository(db)

    # Verify group exists in project
    group = await group_repo.get_by_id(group_id)
    if not group or group.project_id != project_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Group not found"
        )

    # Check if relationship already exists
    existing = await user_to_group_repo.get_by_user_and_group(user_id, group_id)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User already in group"
        )

    # Create relationship
    user_to_group = await user_to_group_repo.create(
        user_id=user_id,
        group_id=group_id
    )

    return {"message": "User added to group successfully", "user_to_group_id": str(user_to_group.ID)}


@router.delete("/{group_id}/users/{user_id}")
async def remove_user_from_group(
    project_id: uuid.UUID,
    group_id: uuid.UUID,
    user_id: uuid.UUID,
    project: Project = Depends(validate_project_key),
    db: AsyncSession = Depends(get_db)
):
    """
    Remove user from group (requires project key).
    """
    # Verify project key matches project_id
    if project.ID != project_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Project ID mismatch"
        )

    from repositories.user_to_user_group_repository import UserToUserGroupRepository
    group_repo = UserGroupRepository(db)
    user_to_group_repo = UserToUserGroupRepository(db)

    # Verify group exists in project
    group = await group_repo.get_by_id(group_id)
    if not group or group.project_id != project_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Group not found"
        )

    # Get relationship
    user_to_group = await user_to_group_repo.get_by_user_and_group(user_id, group_id)
    if not user_to_group:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found in group"
        )

    await user_to_group_repo.delete(user_to_group.ID)

    return {"message": "User removed from group successfully"}


@router.get("/{group_id}/users", response_model=List[dict])
async def list_group_users(
    project_id: uuid.UUID,
    group_id: uuid.UUID,
    project: Project = Depends(validate_project_key),
    db: AsyncSession = Depends(get_db)
):
    """
    Get list of users in group (requires project key).
    """
    # Verify project key matches project_id
    if project.ID != project_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Project ID mismatch"
        )

    from repositories.user_to_user_group_repository import UserToUserGroupRepository
    from repositories.user_repository import UserRepository
    group_repo = UserGroupRepository(db)
    user_to_group_repo = UserToUserGroupRepository(db)
    user_repo = UserRepository(db)

    # Verify group exists in project
    group = await group_repo.get_by_id(group_id)
    if not group or group.project_id != project_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Group not found"
        )

    # Get all user-group relationships for this group
    from database.models import UserToUserGroup
    user_to_groups = await user_to_group_repo.filter(UserToUserGroup.group_id == group_id)

    users = []
    for user_to_group in user_to_groups:
        user = await user_repo.get_by_id(user_to_group.user_id)
        if user:
            users.append({
                "ID": str(user.ID),
                "name": user.name
            })

    return users















