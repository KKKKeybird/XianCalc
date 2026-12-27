"""Offline messages returned alongside stable identifiers.

Keep the original Chinese fields for Python callers. The UI can switch languages
on existing results without invalidating the worksheet cache or rerunning SymPy.
"""

MESSAGES = {
    # query
    "approxSolutions": ("解的近似值", "Approximate solutions"),
    "complexSolutions": ("在复数域中求解", "Solutions over the complex numbers"),
    "sampleRoots": ("找到的数值根（非穷举）", "Numerical roots found (not exhaustive)"),
    "rearranged": ("移项后", "Rearranged equation"),
    "factor": ("因式分解", "Factorization"),
    "dimensions": ("矩阵尺寸", "Matrix dimensions"),
    "rank": ("秩", "Rank"),
    "determinant": ("行列式", "Determinant"),
    "trace": ("迹", "Trace"),
    "inverse": ("逆矩阵", "Inverse"),
    "transpose": ("转置", "Transpose"),
    "rref": ("行最简形", "Reduced row echelon form"),
    "nullspace": ("零空间基", "Null space basis"),
    "charpoly": ("特征多项式", "Characteristic polynomial"),
    "eigenvalues": ("特征值（含重数）", "Eigenvalues with multiplicity"),
    "eigenvectors": ("特征值与对应的基", "Eigenvalues and eigenspace bases"),
    "norm": ("向量长度", "Vector length"),
    "extreme": ("最值", "Extreme value"),
    "argExtreme": ("对应的自变量", "Where the extremum occurs"),
    "primitive": ("原函数", "Antiderivative"),
    "leftLimit": ("左极限", "Left-hand limit"),
    "rightLimit": ("右极限", "Right-hand limit"),
    "firstDerivative": ("一阶导数", "First derivative"),
    "firstTerms": ("前三项", "First three terms"),
    "expand": ("展开", "Expansion"),
    "coordinates": ("变量顺序", "Variable order"),
    "gradient": ("梯度", "Gradient"),
    "hessian": ("海森矩阵", "Hessian"),
    "laplacian": ("拉普拉斯算子", "Laplacian"),
    "primeFactors": ("质因数分解", "Prime factorization"),
    "mixedNumber": ("带分数", "Mixed number"),
    "modulus": ("模", "Modulus"),
    "argument": ("辐角（弧度）", "Argument (radians)"),
    "conjugate": ("共轭", "Complex conjugate"),
    # worksheet
    "resultLength": ("结果过长，无法完整显示", "The result is too long to display in full."),
    "noSolution": ("当前数域无解", "No solution in the selected domain."),
    "definitionSyntax": ("定义请用 a=2 或 f(x)=x^2", "Use a definition such as a=2 or f(x)=x^2."),
    "sameName": (
        "函数名和自变量请使用不同字母",
        "Use different letters for the function and its argument.",
    ),
    "selfReference": (
        "定义不能引用自身，请使用另一个名字",
        "A definition cannot refer to itself. Choose a different name.",
    ),
    "realInequality": (
        "不等式目前仅支持单变量实数，请检查数域",
        "Inequalities require one real variable. Check the domain.",
    ),
    "inequalityTrue": ("不等式成立", "The inequality holds."),
    "inequalityFalse": ("不等式不成立", "The inequality is false."),
    "undetermined": ("无法确定", "Undetermined"),
    "periodicDomain": (
        "暂不支持周期不等式，请限定区间后单独检验",
        "Periodic inequalities are unsupported. Check a restricted interval separately.",
    ),
    "unknownInequality": (
        "暂时无法确定不等式的解集",
        "Could not determine the solution set of this inequality.",
    ),
    "equal": ("等式成立", "The equality holds."),
    "unequal": ("等式不成立", "The equality is false."),
    "minimumNote": (
        "依次为最小值、取到最小值的自变量集合",
        "The minimum is followed by the set of inputs where it is attained.",
    ),
    "maximumNote": (
        "依次为最大值、取到最大值的自变量集合",
        "The maximum is followed by the set of inputs where it is attained.",
    ),
    "eigenvalueNote": (
        "按代数重数列出，包含复特征值",
        "Eigenvalues include complex values and are repeated by algebraic multiplicity.",
    ),
    "eigenvectorNote": (
        "每组依次为特征值和对应特征子空间的一组基",
        "Each group gives an eigenvalue followed by a basis for its eigenspace.",
    ),
    "rootNote": (
        "从指定初值找到的一个近似根，已检验残差，不代表全部解",
        "One approximate root from the initial guess. Its residual was checked. Other roots may exist.",
    ),
    "integralNote": (
        "数值积分估计，显示位数不代表误差上界",
        "Numerical estimate. The displayed precision does not bound the error.",
    ),
    "basisNote": (
        "列出零空间的一组基，空基表示仅含零向量",
        "A basis for the null space. An empty basis means the space contains only the zero vector.",
    ),
    "stationaryNote": (
        "仅列出导数为零的点，另需检查不可导点与边界",
        "Only points with zero derivative are shown. Check boundaries and points of nondifferentiability separately.",
    ),
    "domainNote": ("原式的实数定义域", "Real domain of the original expression."),
    "linearNote": (
        "解向量按列顺序排列，未定分量为自由参数",
        "The solution follows column order. Unspecified components are free parameters.",
    ),
    "symbolic": ("未完全求出，保留符号形式", "Some terms remain in symbolic form."),
    "integralEstimate": (
        "保留积分原式并给出数值估计",
        "The integral is shown with a numerical estimate.",
    ),
    "convergenceKnown": (
        "尚未求出闭式，已单独判定收敛性",
        "No closed form found. Convergence was determined separately.",
    ),
    "convergenceUnknown": (
        "尚未求出闭式，收敛性待定",
        "No closed form found. Convergence is undetermined.",
    ),
    "emptyBasis": (
        "零空间仅含零向量，其基为空集",
        "The null space contains only the zero vector and has an empty basis.",
    ),
    "undefinedOrSingular": (
        "在此处未定义，或矩阵不可逆",
        "Undefined here, or the matrix is singular.",
    ),
    "shape": ("矩阵维度不匹配", "Matrix dimensions do not match."),
    "overflow": (
        "运算超出范围，请拆分表达式",
        "Calculation limit exceeded. Split the expression into smaller parts.",
    ),
    "calculationFailed": (
        "暂时无法计算，请检查表达式、参数和数域",
        "Check the expression, parameters and domain.",
    ),
    "continuity": ("实数连续区间", "Real intervals of continuity"),
    "secondDerivative": ("二阶导数", "Second derivative"),
    "zeros": ("零点", "Zeros"),
    "stationary": ("驻点横坐标", "Stationary points (x-coordinates)"),
    "positiveDerivative": ("导数为正", "Positive derivative"),
    "negativeDerivative": ("导数为负", "Negative derivative"),
    "apart": ("部分分式", "Partial fractions"),
    "asymptote": ("无穷远渐近线", "Asymptote at infinity"),
    "realRange": ("实数值域", "Real range"),
    "period": ("周期", "Period"),
    "indefiniteIntegral": ("不定积分", "Indefinite integral"),
    "rowLimit": ("每个工作区最多 80 行", "A workspace can contain up to 80 rows."),
    "singleQuery": ("查询只支持一条表达式", "Enter one expression per query."),
    "plotRange": ("请缩小或重置坐标范围", "Zoom out or reset the axes."),
    "unknownAction": ("未知操作", "Unknown action."),
    # systems
    "scalarRelation": ("请输入标量关系式", "Enter a scalar relation."),
    "chainVariable": (
        "连写不等式仅支持一个实变量",
        "Chained inequalities require one real variable.",
    ),
    "periodic": ("暂不支持周期不等式", "Periodic inequalities are unsupported."),
    "systemSize": ("方程组需包含 1 至 8 个未知数", "Use 1 to 8 unknowns in a system."),
    "systemType": (
        "目前支持线性方程组和有限解的多项式、有理方程组",
        "Supported systems are linear systems and polynomial or rational systems with finitely many solutions.",
    ),
    "coefficients": ("系数矩阵", "Coefficient matrix"),
    "coefficientRank": ("系数矩阵的秩", "Rank of the coefficient matrix"),
    "augmentedRref": ("增广矩阵的行最简形", "Reduced row echelon form of the augmented matrix"),
    "nonlinearSize": (
        "非线性方程组最多四个变量，总次数上限为 6",
        "Nonlinear systems support up to four variables and total degree 6.",
    ),
    "polynomialSystem": (
        "暂时无法完整求出这组多项式的解",
        "Could not find all solutions of this polynomial system.",
    ),
    "realSolutions": (
        "无法确定部分解是否为实数",
        "Could not determine whether some solutions are real.",
    ),
    "parameterDomain": (
        "参数解含额外定义域限制，请进一步限定变量",
        "Parametric solutions have additional domain constraints. Restrict the variables further.",
    ),
    "candidateCheck": (
        "候选解未能通过原式检验",
        "A candidate solution failed verification in the original equations.",
    ),
    "freeComplex": ("自由变量 {0} 取任意复数", "Free variables {0} may take any complex values."),
    "freeReal": ("自由变量 {0} 取任意实数", "Free variables {0} may take any real values."),
    "odeParameters": (
        "微分方程暂限无额外参数或定义域限制的 y(x)",
        "Use y(x) without extra parameters or domain restrictions.",
    ),
    "odeOrder": (
        "请用 y(x) 和一至四阶导数表示常微分方程",
        "Use y(x) and derivatives of order 1 to 4.",
    ),
    "initialSyntax": (
        "初值请写成 y(0)=1 或 y'(0)=0",
        "Write initial conditions as y(0)=1 or y'(0)=0.",
    ),
    "initialConstants": (
        "初始点和初值需要常数",
        "The initial point and initial values must be constants.",
    ),
    "initialDuplicate": ("初值重复", "Duplicate initial condition."),
    "odeFailure": (
        "未能求解该微分方程，请检查方程及初值",
        "Could not solve the differential equation. Check the equation and initial conditions.",
    ),
    "odeExplicit": ("暂未得到可验证的显式解", "Could not verify an explicit solution."),
    "odeCheck": (
        "解未通过原方程或初值检验",
        "The solution failed verification against the equation or initial conditions.",
    ),
    "residual": ("代回原方程的残差", "Residual after substitution"),
    "odeNote": (
        "已代回检验，解在原方程与表达式均有定义的区间上成立，可能另有特解",
        "Verified by substitution on intervals where both expressions are defined. Additional special solutions may exist.",
    ),
    # convergence
    "ratioZero": (
        "比值判别法，通项绝对值之比趋于 0",
        "By the ratio test, the ratio of successive absolute terms tends to zero.",
    ),
    "uniformBounded": (
        "每个有界闭区间上一致收敛",
        "Uniform convergence on every bounded closed interval.",
    ),
    "ratioNonzero": (
        "比值判别法，非零底数处通项不趋于 0",
        "By the ratio test, the terms do not tend to zero for a nonzero base.",
    ),
    "pComparison": (
        "边界上与收敛的 p 级数作极限比较",
        "Limit comparison with a convergent p-series on the boundary.",
    ),
    "uniformWeierstrass": (
        "由 Weierstrass 判别法，在整个收敛域上一致收敛",
        "Uniform convergence on the entire convergence set by the Weierstrass M-test.",
    ),
    "boundaryDirichlet": (
        "边界上按 p 级数与狄利克雷判别法分别检验",
        "The p-series test and Dirichlet’s test apply at the boundary.",
    ),
    "uniformAway": (
        "在收敛域中与公比 1 保持正距离的闭集上一致收敛",
        "Uniform convergence on closed subsets of the convergence set where the common ratio stays a positive distance from 1.",
    ),
    "ratioBoundary": (
        "比值判别法，边界上通项不趋于 0",
        "Ratio test. On the boundary the terms do not tend to zero.",
    ),
    "uniformCompact": (
        "在收敛域内的任意紧集上一致收敛",
        "Uniform convergence on every compact subset of the interior of the convergence set.",
    ),
    "logComparison": (
        "边界用对数级数比较与狄利克雷判别法",
        "Comparison with a logarithmic series and Dirichlet’s test at the boundary.",
    ),
    "nonuniform": (
        "整个收敛域上不一致收敛。在与公比 1 保持正距离的闭集上一致收敛",
        "Convergence is not uniform on the entire set. It is uniform on closed subsets where the common ratio stays a positive distance from 1.",
    ),
    "trigComparison": (
        "三角函数的绝对值不超过 1，可用收敛的 p 级数控制",
        "The trigonometric factor is bounded by 1 in absolute value, so a convergent p-series dominates the terms.",
    ),
    "uniformRealWeierstrass": (
        "由 Weierstrass 判别法，在整个实轴上一致收敛",
        "Uniform convergence on the real line by the Weierstrass M-test.",
    ),
    "trigDirichlet": (
        "狄利克雷判别法与三角函数平方的半角公式",
        "Dirichlet’s test and the half-angle identities for squared trigonometric functions.",
    ),
    "uniformTrig": (
        "在远离 2π 整数倍的闭区间上一致收敛",
        "Uniform convergence on closed intervals away from integer multiples of 2π.",
    ),
    "termTest": ("通项必须趋于 0", "The terms must tend to zero."),
    "zeroTerms": ("通项恒为零", "All terms are zero."),
    "pTest": ("p 级数判别法", "p-series test"),
    "uniformHalfPlane": (
        "在实部不小于 1 + δ 的区域上一致收敛，δ > 0",
        "Uniform convergence where the real part is at least 1 + δ for any δ > 0.",
    ),
    "alternating": ("交错级数与 p 级数判别法", "Alternating series and p-series tests"),
    "uniformPositive": (
        "在任意 x ≥ δ > 0 上一致收敛",
        "Uniform convergence on x ≥ δ for any δ > 0.",
    ),
    "squareBound": ("通项绝对值不超过 1/n²", "Each term has absolute value at most 1/n²."),
    "uniformReal": ("在整个实轴上一致收敛", "Uniform convergence on the real line."),
    "convergenceType": ("收敛类型", "Type of convergence"),
    "conditional": ("条件收敛", "Conditional convergence"),
    "absolute": ("绝对收敛", "Absolute convergence"),
    "criterion": ("判别依据", "Convergence test"),
    "realInterval": ("实数收敛区间", "Real interval of convergence"),
    "convergenceDomain": ("收敛域", "Domain of convergence"),
    "radius": ("中心与收敛半径", "Center and radius of convergence"),
    "absoluteEverywhere": (
        "收敛域内均绝对收敛",
        "Absolute convergence throughout the convergence set.",
    ),
    "undefinedTerm": ("通项未定义", "Undefined term"),
    "divergent": ("发散", "Divergent"),
    "boundary": ("边界点", "Boundary point"),
    "uniform": ("一致收敛", "Uniform convergence"),
    # sums
    "sumDomain": (
        "无法确认求和或连乘范围内的定义域",
        "Could not verify the domain over the summation or product range.",
    ),
    "rangeTerms": (
        "范围内含未定义项或条件未确定",
        "Some terms are undefined or their conditions could not be verified.",
    ),
    "integerLower": (
        "无穷级数请指定整数下限",
        "Use an integer lower bound for an infinite series.",
    ),
    "lowerTooLarge": ("无穷级数下限过大", "The lower bound of the infinite series is too large."),
    "seriesUndefined": ("级数含未定义项", "The series contains an undefined term."),
    "geometricTest": (
        "等比级数，首项为零或公比的绝对值小于 1",
        "Geometric series with zero first term or common ratio of absolute value less than 1.",
    ),
    "geometricDiverges": (
        "等比级数发散，公比的绝对值必须小于 1",
        "The series diverges. The common ratio must have absolute value less than 1.",
    ),
    "seriesDiverges": ("级数发散", "The series diverges."),
    "realScope": ("实数适用范围", "Valid real inputs"),
    "ratio": ("公比", "Common ratio"),
    "partialSum": ("部分和", "Partial sum"),
    "ratioOne": ("公比为 1", "Common ratio of 1"),
    "expansionAtZero": ("闭式在零点的展开", "Series expansion of the closed form at zero"),
    # calculus
    "onlyOneVariable": (
        "请先为其他参数赋值，仅保留一个实变量",
        "Assign values to all parameters except one real variable.",
    ),
    "domainUnknown": ("无法确认定义域", "Could not determine the domain."),
    "emptyInterval": (
        "所选区间内没有定义点",
        "The function is undefined throughout the selected interval.",
    ),
    "unattained": (
        "没有可取到的最值，请查看值域和区间端点",
        "No extremum is attained. Check the range and endpoints.",
    ),
    "extremaUnknown": ("无法确认最值点", "Could not determine where the extremum occurs."),
    "limitVariable": ("极限点不能含有当前变量", "The limit point cannot contain the variable."),
    "infiniteDirection": (
        "无穷远处无需指定单侧方向",
        "A one-sided direction is unnecessary at infinity.",
    ),
    "infiniteDomain": (
        "定义域不能趋向指定无穷远",
        "The domain does not extend to the specified infinity.",
    ),
    "limitDirection": (
        "定义域无法从该侧逼近，请检查极限方向",
        "The point cannot be approached from this side of the domain. Check the direction.",
    ),
    "limitUnknown": ("未能求出双侧极限", "Could not find the two-sided limit."),
    "limitsDiffer": (
        "左右极限不同，双侧极限不存在",
        "The one-sided limits differ. The two-sided limit does not exist.",
    ),
    "limitsUnverified": (
        "无法确认左右极限相等",
        "Could not verify that the two one-sided limits agree.",
    ),
    "limitOscillation": (
        "极限不存在或振荡",
        "The limit does not exist or the expression oscillates.",
    ),
    "intervalDomain": (
        "无法确认含参数积分区间的定义域",
        "Could not verify the domain over this parameter-dependent interval.",
    ),
    "endpointUndefined": ("积分端点未定义", "An integration endpoint is undefined."),
    "integralParameters": (
        "请先确定积分中的参数",
        "Assign values to the parameters in the integral first.",
    ),
    "intervalInvalid": (
        "积分区间超出定义域或奇点过多",
        "The interval extends outside the domain or contains too many singularities.",
    ),
    "improper": (
        "反常积分发散或存在未处理的奇点",
        "The improper integral diverges or has unresolved singularities.",
    ),
    "improperUnknown": (
        "无法确认各段反常积分均收敛",
        "Could not verify convergence of every part of the improper integral.",
    ),
    "finiteGuess": ("请给出有限实数初值或区间", "Supply a finite real initial guess or interval."),
    "numericContinuous": (
        "数值积分需要闭区间上连续，请检查奇点",
        "Numerical integration requires continuity on the closed interval. Check for singularities.",
    ),
    "numericPrecision": (
        "数值积分未达到所需精度",
        "Numerical integration did not reach the requested precision.",
    ),
    "numericInfinite": ("无法获得有限数值积分", "Could not obtain a finite numerical integral."),
    "missingVariable": ("表达式不含求根变量", "The expression does not contain the root variable."),
    "rootFailure": (
        "求根未收敛，请换一个初值",
        "Root finding did not converge. Try a different initial guess.",
    ),
    "rootDomain": (
        "候选根不在原式的实数定义域内",
        "The candidate root lies outside the real domain of the original expression.",
    ),
    "residualCheck": ("候选根未通过残差检验", "The candidate root failed the residual check."),
    "unstable": (
        "迭代未稳定，可能趋向无穷，请更换初值",
        "Iteration is unstable and may diverge. Try another initial guess.",
    ),
    "noIsolatedRoot": ("原式没有孤立零点", "The expression has no isolated zero."),
    "numericSyntax": (
        "请使用 nsolve(表达式,x,初值) 或 nint(表达式,x,下限,上限)",
        "Use nsolve(expr,x,guess) or nint(expr,x,lower,upper).",
    ),
    "coordinateCount": (
        "坐标最多八个，除混合偏导外不能重复",
        "Use up to eight coordinates. Repetition is allowed only for mixed partial derivatives.",
    ),
    "vectorField": (
        "请使用行向量或列向量表示向量场",
        "Use a row or column vector for the vector field.",
    ),
    "vectorDimension": ("向量和坐标的维度必须相同", "Vector and coordinate dimensions must match."),
    "curlDimension": ("旋度需要三维向量场", "Curl requires a three-dimensional vector field."),
    "scalarFunction": ("请提供标量函数", "Supply a scalar function."),
    # brackets
    "bracketArgs": ("请检查方括号和参数", "Check square brackets and arguments."),
    "braces": ("请用花括号列出参数", "List arguments in braces."),
    "seriesArguments": (
        "请指定展开变量、中心和阶数",
        "Specify the variable, center and order of expansion.",
    ),
    "allUnknowns": ("方程组请列出所有未知数", "List all unknowns in the system."),
    "unsupportedBracket": ("暂不支持该方括号写法 {0}", "Unsupported bracket notation for {0}."),
    "closeBracket": ("请补全方括号", "Complete the square brackets."),
    "nesting": ("嵌套指令过多", "Too many nested commands."),
    # mathcore
    "singleLetter": (
        "请使用单个字母作为变量，e 和 i 为常量",
        "Use one letter per variable. e and i are constants.",
    ),
    "integerRange": ("请输入 {0} 到 {1} 之间的整数", "Enter an integer between {0} and {1}."),
    "undefined": ("在此处未定义", "Undefined at this point."),
    "infiniteResult": (
        "结果含无穷量，请检查是否收敛",
        "The result contains infinity. Check convergence.",
    ),
    "exactSize": (
        "精确结果过大，请减小参数",
        "The exact result is too large. Reduce the parameters.",
    ),
    "complexity": (
        "表达式过于复杂，请拆分计算",
        "The expression is too complex. Split it into smaller parts.",
    ),
    "outsideDomain": (
        "在此处未定义，超出原式定义域",
        "Undefined here, outside the domain of the original expression.",
    ),
    "tooManyConditions": ("条件过多，请拆分计算", "Too many conditions. Split the calculation."),
    "specifyVariable": ("请指定一个变量", "Specify a variable."),
    "functionDerivative": (
        "请先定义函数，导数阶数上限为 12",
        "Define the function first. The maximum derivative order is 12.",
    ),
    "listCoordinates": (
        "请在表达式后列出坐标，例如 grad(x*y,x,y)",
        "List the coordinates after the expression, as in grad(x*y,x,y).",
    ),
    "listVariable": (
        "请指定表达式和变量，例如 diff(x^2,x)",
        "Specify the expression and variable, as in diff(x^2,x).",
    ),
    "transformVariables": (
        "请选取独立的变换变量，并检查原式定义域",
        "Choose independent transform variables and check the original domain.",
    ),
    "laplaceFailure": ("未求出拉普拉斯变换", "Could not find the Laplace transform."),
    "inverseLaplaceFailure": (
        "未求出逆拉普拉斯变换",
        "Could not find the inverse Laplace transform.",
    ),
    "boundVariable": (
        "上下限不能含有当前积分或求和变量",
        "Bounds cannot contain the integration or summation variable.",
    ),
    "diverges": ("结果发散", "The result diverges."),
    "numericReal": (
        "数值求根和积分请使用实数模式",
        "Use real mode for numerical roots and integrals.",
    ),
    "realIntervalRequired": ("请使用实数模式和实数区间", "Use real mode and a real interval."),
    "reversedInterval": ("区间下限不能大于上限", "The lower bound cannot exceed the upper bound."),
    "arity": (
        "请检查参数个数，可在帮助中查看示例",
        "Check the number of arguments. See Help for examples.",
    ),
    "setArithmetic": (
        "解集不能直接参与算术运算",
        "Solution sets cannot be used directly in arithmetic.",
    ),
    "statisticsData": (
        "统计量请使用逗号分隔的有限实数",
        "Enter comma-separated finite real numbers for statistics.",
    ),
    "integerList": ("请输入以逗号分隔的整数", "Enter comma-separated integers."),
    "matrixInverse": ("矩阵请使用 inv 求逆", "Use inv to invert a matrix."),
    "exponentRange": ("指数过大或不是有限数", "The exponent is too large or is not finite."),
    "zeroPowerZero": ("0 的 0 次方未定义", "Zero to the power of zero is undefined."),
    "expansionSize": (
        "展开项过多，请减小多项式次数",
        "Too many terms in the expansion. Reduce the polynomial degree.",
    ),
    "invalidArguments": (
        "运算不适用于这些参数，请检查类型和个数",
        "Check the types and number of arguments for this operation.",
    ),
    # operators
    "vectorRequired": ("请提供行向量或列向量", "Supply a row or column vector."),
    "matrixRequired": ("请提供矩阵", "Supply a matrix."),
    "twoArrays": ("需要两个向量或矩阵参数", "Supply two vectors or matrices."),
    "matrixRows": (
        "矩阵行数应等于常数向量长度",
        "The number of matrix rows must match the length of the constant vector.",
    ),
    "matrixValues": ("请先给矩阵参数赋值", "Assign values to the matrix parameters first."),
    "vectorLengths": ("两个向量的维度必须相同", "The vectors must have the same dimension."),
    "angleVectors": ("夹角需要两个已知实向量", "An angle requires two known real vectors."),
    "zeroDirection": ("零向量没有确定方向", "A zero vector has no direction."),
    "oneMatrix": ("请只提供一个矩阵", "Supply just one matrix."),
    "matrixParameters": (
        "为避免遗漏参数退化情形，请先给矩阵参数赋值",
        "Assign values to matrix parameters first to account for degenerate cases.",
    ),
    "squareMatrix": ("该运算要求方阵", "This operation requires a square matrix."),
    "eigenSize": (
        "精确特征分解限五阶以内",
        "Exact eigendecomposition supports matrices up to 5×5.",
    ),
    "finiteReal": ("请提供有限实数", "Supply finite real numbers."),
    "dataLengths": ("请提供长度相同的两组数据", "Supply two datasets of equal length."),
    "constantCorrelation": (
        "常量序列的相关系数未定义",
        "Correlation is undefined for a constant sequence.",
    ),
    "standardDeviation": ("标准差必须为正数", "The standard deviation must be positive."),
    "probability": (
        "成功概率应在 0 和 1 之间",
        "The probability of success must be between 0 and 1.",
    ),
    "integerCount": ("次数必须是整数", "The count must be an integer."),
    "negativeMean": ("平均发生次数不能为负", "The mean number of occurrences cannot be negative."),
    "distribution": (
        "请检查分布参数或样本个数",
        "Check the distribution parameters or sample count.",
    ),
    # relations
    "closeParenthesis": ("请补全括号", "Complete the parentheses."),
    "relationCount": ("一次最多处理十个关系式", "Use at most ten relations at a time."),
    "systemEquals": (
        "方程组的每一行都需要一个等号",
        "Each row in the system must contain an equals sign.",
    ),
    # parser
    "lineLength": ("单行最多 1024 个字符", "Each line can contain up to 1024 characters."),
    "unsupportedFunction": ("暂不支持函数 {0}", "Unsupported function {0}."),
    "emptySlots": ("请填完公式中的空格", "Fill in the empty slots in the formula."),
    "unsupportedSymbol": ("暂不支持符号 {0}", "Unsupported symbol {0}."),
    "unsupportedCommand": ("暂不支持命令 {0}", "Unsupported command {0}."),
    "longFormula": ("请将长公式拆成多行", "Split long formulas across several lines."),
    "splitRelations": ("请将多个关系式分行输入", "Enter separate relations on separate lines."),
    "parentheses": ("请检查括号", "Check the parentheses."),
    "incompleteRelation": ("请补全关系式", "Complete the relation."),
    "missing": ("缺少 {0}", "Missing {0}."),
    "incomplete": ("请补全表达式", "Complete the expression."),
    "syntaxNear": ("请检查 {0} 附近的写法", "Check the syntax near {0}."),
    "useParentheses": ("请使用括号", "Use parentheses."),
    "missingOperator": ("两个数之间需要运算符", "Insert an operator between the two numbers."),
    "bothBounds": ("请同时给出上下限", "Supply both bounds."),
    "numberLength": ("单个数字最多 100 位", "A number can contain up to 100 digits."),
    "matrixSize": (
        "矩阵各行需等长，最多 10×10",
        "Use rows of equal length and a matrix no larger than 10×10.",
    ),
    "inverseTrig": (
        "请用 arcsin、arccos、arctan 或显式分数区分反函数与倒数",
        "Use arcsin, arccos, arctan or explicit fractions to distinguish inverse functions from reciprocals.",
    ),
    # input
    "inputLength": (
        "请输入不超过 1024 个字符的表达式",
        "Enter an expression of up to 1024 characters.",
    ),
    "derivativeBody": (
        "请在求导符号后输入表达式",
        "Enter an expression after the derivative operator.",
    ),
    "incompleteCommand": (
        "请补全指令，可点击下方模板查看格式",
        "Complete the command. Select a template below for an example.",
    ),
    "variableCount": ("请检查变量与参数个数", "Check the variables and argument count."),
    "groupEquations": ("请检查每个方程的分组", "Check the grouping in each equation."),
    "relationSymbol": ("请检查关系符号", "Check the relation symbol."),
    "ambiguous": (
        "请用括号明确运算顺序，或切换至公式编辑",
        "Use parentheses to clarify the order of operations or switch to Formula.",
    ),
    "parseFailure": ("请检查括号、上下限和参数", "Check the parentheses, bounds and arguments."),
    # bridge
    "timeout": (
        "计算超时，请简化表达式后重试",
        "Calculation timed out. Simplify the expression and try again.",
    ),
    "workerExit": ("计算进程已退出，可重新计算", "The calculation process exited. Try again."),
    "sessionInvalid": (
        "上次工作区无法读取，已将原文件改名保留",
        "Could not read the last workspace. The original file was renamed and kept.",
    ),
    "sessionRecovery": (
        "工作区不可读，当前编辑将另存为恢复文件",
        "The workspace could not be read. Changes will be saved to a recovery file.",
    ),
    "preferencesInvalid": (
        "无法读取查询偏好，已使用默认设置",
        "Could not read query preferences. Using defaults.",
    ),
}


def present(record):
    """Expand only UI metadata. Never translate LaTeX, variable names or input."""
    result = record.copy()
    for field in ("title", "text", "note", "error"):
        value = record.get(field)
        if not value:
            continue
        key, *args = value if isinstance(value, tuple) else (value,)
        zh, en = MESSAGES[key]
        result[field + "Id"] = key
        result[field] = zh.format(*args)
        result[field + "En"] = en.format(*args)
    return result
