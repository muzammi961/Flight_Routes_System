from django.shortcuts import render, redirect
from .models import Airport
from collections import deque

def add_airport(request):
    """Create form to add Airport Route with code, position, and duration"""
    airports = Airport.objects.all()
    
    if request.method == "POST":
        code = request.POST.get("code")
        position = request.POST.get("position")
        duration = request.POST.get("duration")
        left_id = request.POST.get("left")
        right_id = request.POST.get("right")
        
        left = Airport.objects.filter(id=left_id).first() if left_id else None
        right = Airport.objects.filter(id=right_id).first() if right_id else None
        Airport.objects.create(code=code,position=position,duration=int(duration),left=left,right=right)
        return redirect("add_airport")
    
    return render(request, "add_airport.html", {"airports": airports})


def find_nth_node(request):
    """
    Question 1: Find the Nth Left or Right Node in an Airport Route
    Uses simple tree traversal
    """
    airports = Airport.objects.all()
    result = None
    error = None
    if request.method == "POST":
        start_id = request.POST.get("start_airport")
        direction = request.POST.get("direction")
        n = request.POST.get("n")
        try:
            n = int(n)
            current = Airport.objects.get(id=start_id)
            # Traverse n times in the specified direction
            for i in range(n):
                if direction == "left":
                    current = current.left
                elif direction == "right":
                    current = current.right
                if not current:
                    error = f"Path ended at step {i+1}. No {direction} child exists."
                    break
            result = current
        except Airport.DoesNotExist:
            error = "Starting airport not found."
        except ValueError:
            error = "Invalid value for N."
    return render(request, "nth_node.html", {"airports": airports,"result": result,"error": error})


def longest_node(request):
    """
    Question 2: Find the Longest Node based on duration in the Airport
    Simple query - no complex DSA needed
    """
    airport = Airport.objects.order_by("-duration").first()
    return render(request, "longest.html", {"airport": airport})


def find_path(root, target_id, path):
    """
    DFS (Depth First Search) to find path from root to target node
    Returns True if path found, False otherwise
    Path is stored in the 'path' list passed by reference
    """
    if root is None:
        return False
    # Add current node to path
    path.append(root)
    # If current node is target, path found
    if root.id == target_id:
        return True
    # Recursively search in left and right subtrees
    if (root.left and find_path(root.left, target_id, path)) or \
       (root.right and find_path(root.right, target_id, path)):
        return True
    # If not found, remove current node from path (backtrack)
    path.pop()
    return False


def find_lca(root, id1, id2):
    """
    Find Lowest Common Ancestor (LCA) of two nodes
    Uses recursive approach
    """
    if root is None:
        return None
    
    # If either id matches root, return root
    if root.id == id1 or root.id == id2:
        return root
    
    # Recursively find LCA in left and right subtrees
    left_lca = find_lca(root.left, id1, id2)
    right_lca = find_lca(root.right, id1, id2)
    
    # If both left and right return non-null, current node is LCA
    if left_lca and right_lca:
        return root
    
    # Otherwise return non-null value
    return left_lca if left_lca else right_lca


def get_root_airport():
    """
    Find the root node (node with no parents)
    """
    all_airports = Airport.objects.all()
    children_ids = set()
    
    # Collect all children IDs
    for airport in all_airports:
        if airport.left:
            children_ids.add(airport.left.id)
        if airport.right:
            children_ids.add(airport.right.id)
    
    # Root is the node that's not anyone's child
    for airport in all_airports:
        if airport.id not in children_ids:
            return airport
    
    return None


def shortest_between_two(request):
    airports = Airport.objects.all()
    result = None
    error = None
    path_info = None
    
    if request.method == "POST":
        airport1_id = request.POST.get("airport1")
        airport2_id = request.POST.get("airport2")
        
        try:
            airport1_id = int(airport1_id)
            airport2_id = int(airport2_id)
            
            # Get root of the tree
            root = get_root_airport()
            
            if not root:
                error = "Cannot find root of tree. Make sure tree structure is valid."
                return render(request, "shortest.html", {"airports": airports,"result": result,"error": error})
            
            # Find paths from root to both airports
            path1 = []
            path2 = []
            
            find_path(root, airport1_id, path1)
            find_path(root, airport2_id, path2)
            
            if not path1 or not path2:
                error = "One or both airports not found in the tree."
                return render(request, "shortest.html", {"airports": airports,"result": result,"error": error})
            # Find LCA (Lowest Common Ancestor)
            lca = find_lca(root, airport1_id, airport2_id)
            # Get the path between the two nodes
            # Path includes: path from airport1 to LCA + path from LCA to airport2
            path_between = []
            # Get path from airport1 to LCA (in reverse)
            temp_path = []
            find_path(root, airport1_id, temp_path)
            path1_to_lca = []
            for node in temp_path:
                path1_to_lca.append(node)
                if node.id == lca.id:
                    break
            path1_to_lca.reverse()

            temp_path = []
            find_path(root, airport2_id, temp_path)
            path_lca_to_2 = []
            found_lca = False
            for node in temp_path:
                if node.id == lca.id:
                    found_lca = True
                if found_lca:
                    path_lca_to_2.append(node)
            path_between = path1_to_lca + path_lca_to_2[1:]
            
            if path_between:
                result = min(path_between, key=lambda x: x.duration)
                path_info = " -> ".join([f"{node.code}({node.duration})" for node in path_between])
            else:
                error = "Could not find path between the two airports."
        except ValueError:
            error = "Invalid airport selection."
        except Exception as e:
            error = f"An error occurred: {str(e)}"
    return render(request, "shortest.html", {"airports": airports,"result": result,"error": error,"path_info": path_info})
